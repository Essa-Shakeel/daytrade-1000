"""The SPEC.md ranking rule: variant gates, base gates, Deflated Sharpe over 1000 trials, hourly-sample check, picks."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

import engine as E

N_TRIALS = 1000


def _module(base):
    p = next((Path(__file__).parent / "rules").glob(f"b{base}_*.py"))
    spec = importlib.util.spec_from_file_location(p.stem, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def add_dsr(df):
    """DSR per variant, each data type against its own spread of OOS Sharpes, always with N = 1000."""
    df["DSR"] = np.nan
    ok = df.get("error", pd.Series(np.nan, index=df.index)).isna()
    for kind in ("daily", "hourly"):
        k = ok & (df.data == kind)
        if k.sum() < 2:
            continue
        sr0 = E.dsr_threshold(df.loc[k, "_sr_d"].astype(float).values, N_TRIALS)
        df.loc[k, "DSR"] = [E.psr(r._sr_d, sr0, r._n, r._skew, r._kurt) for _, r in df[k].iterrows()]
    return df


def hourly_check(row, f, hf):
    """Rebuild a daily rule's gross P&L from the hourly bars (bar-1 open to 16:00 close) over the hourly window."""
    m = _module(row.base)
    w = E._clean(m.signal(E.daily_view(f), **json.loads(row.params)), f["Close"].index)
    h = E.hourly_view(hf, f)
    days = pd.DatetimeIndex(sorted(set(h.day[h.full])))
    first = h.o[(h.bar == 1).values].set_axis(h.day[h.bar == 1].values)
    last = h.c[(h.bar == 7).values].set_axis(h.day[h.bar == 7].values)
    days = days.intersection(first.index).intersection(last.index).intersection(w.index)
    rh = (last.loc[days] / first.loc[days] - 1)
    rd = (f["Close"] / f["Open"] - 1).loc[days]
    ww = w.loc[days]
    ph, pd_ = (ww * rh).sum(axis=1), (ww * rd).sum(axis=1)
    traded = ww.abs() > 0
    open_err = (f["Open"].loc[days] / first.loc[days] - 1).abs()[traded].stack().mean()
    tol = (E.MOO * traded).sum().sum() / max(traded.values.sum(), 1)
    corr = float(np.corrcoef(ph, pd_)[0, 1]) if ph.std() > 0 and pd_.std() > 0 else np.nan
    return corr, float(open_err), bool(corr >= 0.95 and open_err <= tol), float(ph.sum())


def rank(df, curves, f, hf):
    df = add_dsr(df)
    err = df.get("error", pd.Series(np.nan, index=df.index)).notna()
    df["gate_ok"] = (~err & df.lookahead_ok.eq(True) & (df.OOS_Trades >= 200) & (df.IS_Sharpe > 0)
                     & (df.OOS_Sharpe > 0) & (df.OOS_Sharpe_2x > 0))
    rows = []
    for base, g in df[~err].groupby("base"):
        rep = g.loc[g.IS_Sharpe.idxmax()]  # chosen in-sample only
        rows.append({
            "base": base, "name": g.name.iloc[0], "family": g.family.iloc[0], "data": g.data.iloc[0],
            "variants_pos": int((g.OOS_Sharpe > 0).sum()), "score": float(g.OOS_Sharpe.median()),
            "median_2x": float(g.OOS_Sharpe_2x.median()), "rep": rep.id, "rep_OOS": rep.OOS_Sharpe,
            "rep_DSR": rep.DSR, "rep_gate": bool(rep.gate_ok),
        })
    b = pd.DataFrame(rows)
    b["base_ok"] = (b.variants_pos >= 7) & (b.median_2x > 0)
    b["significant"] = b.base_ok & b.rep_gate & (b.rep_DSR >= 0.95)
    b["status"] = np.select(
        [b.data == "hourly", b.significant, b.base_ok], ["provisional (short hourly sample)",
                                                          "passes every gate", "not significant after 1000 trials"],
        "fails base gates")
    b["hourly_check"] = ""
    picks = []
    for _, r in b[b.significant & (b.data == "daily")].sort_values("score", ascending=False).iterrows():
        fam = r.family.replace(" (control)", "")
        if "(control)" in r.family or any(p["family_base"] == fam for p in picks):
            continue
        uses = getattr(_module(r.base), "USES", [])
        if any(p["base"] in uses or r.base in p["uses"] for p in picks):
            continue  # an ensemble blocks its constituents and the reverse
        if any(abs(curves[r.rep][E.EVAL_START:].corr(curves[p["rep"]][E.EVAL_START:])) >= 0.7 for p in picks):
            continue
        corr, open_err, passed, pnl = hourly_check(df.set_index("id").loc[r.rep].rename(r.rep), f, hf)
        b.loc[b.base == r.base, "hourly_check"] = f"corr {corr:.2f}, open gap {open_err * 1e4:.1f}bp"
        if not passed:
            continue
        picks.append({**r.to_dict(), "family_base": fam, "uses": uses})
        if len(picks) == 3:
            break
    b = b.sort_values("score", ascending=False)
    df.attrs["bases"] = b
    pick_ids = [p["rep"] for p in picks]
    df["pick"] = df.id.isin(pick_ids)
    return df, df.set_index("id").loc[pick_ids].reset_index() if pick_ids else df.iloc[:0]
