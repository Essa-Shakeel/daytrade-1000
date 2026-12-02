"""Backtest every rule variant in rules/ and write results/.

    python run.py                 # all rules, ranking, tables and charts
    python run.py --ids 1-12      # a subset of base rules, printed only (for development)
"""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

import engine as E

ROOT = Path(__file__).parent
OUT = ROOT / "results"
DAILY_CUT = "2012-06-29"           # lookahead test: history cut here must give identical signals before it
HOURLY_CUT = "2025-06-11 12:30"    # a mid-session bar in the hourly sample


def rules(lo=1, hi=999):
    for p in sorted((ROOT / "rules").glob("b[0-9][0-9][0-9]_*.py")):
        if lo <= int(p.stem[1:4]) <= hi:
            spec = importlib.util.spec_from_file_location(p.stem, p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            yield p.stem, m


def run_variant(m, p, f, hf):
    if m.DATA == "daily":
        sig = m.signal(E.daily_view(f), **p)
        net, gross, w = E.daily_backtest(sig, f)
        net2 = E.daily_backtest(sig, f, 2.0)[0]
        st = E.stats(net, gross, w, net2, E.EVAL_START, E.OOS_START)
        st["Early_Sharpe"] = E.sharpe(net[:"2002-12-31"])
        cut = f["Close"][:DAILY_CUT].index
        ok = E.same(E._clean(sig, f["Close"].index), E._clean(m.signal(E.daily_view(f, DAILY_CUT), **p), cut),
                    DAILY_CUT)
    else:  # hourly
        h = E.hourly_view(hf, f)
        sig = m.signal(h, **p)
        net, gross, w = E.hourly_backtest(sig, hf, f)
        net2 = E.hourly_backtest(sig, hf, f, 2.0)[0]
        w_day = w.abs().groupby(h.day.values).max()  # one trade unit per ticker per session
        days = net.index
        st = E.stats(net, gross, w_day, net2, days[0], days[len(days) // 2])
        st["Early_Sharpe"] = np.nan
        cut = pd.Timestamp(HOURLY_CUT, tz="America/New_York")
        hc = E.hourly_view(hf, f, cut)
        ok = E.same(E._clean(sig, h.c.index), E._clean(m.signal(hc, **p), hc.c.index), cut)
    return st, ok, net


def evaluate(lo, hi, f, hf, verbose=True):
    rows, curves = [], {}
    for stem, m in rules(lo, hi):
        if m.DATA not in ("daily", "hourly"):
            continue  # minute rules wait for minute data
        for v, p in enumerate(m.GRID, 1):
            aid = f"DT-{stem[1:4]}-{v:02d}"
            row = {"id": aid, "base": stem[1:4], "slug": stem[5:], "name": m.NAME, "family": m.FAMILY,
                   "data": m.DATA, "params": json.dumps(p), "source": m.SOURCE}
            try:
                st, ok, net = run_variant(m, p, f, hf)
                row.update(st)
                row["lookahead_ok"] = ok
                curves[aid] = net
            except Exception as ex:  # one broken rule must not stop the other 999
                row["error"] = f"{type(ex).__name__}: {ex}"
            rows.append(row)
            if verbose:
                print(f"{aid} {stem[5:28]:24s} " + (row.get("error") or
                      f"trades {row['Trades']:5d}  net {row['Net_bps']:6.2f}bp  Sharpe {row['Sharpe']:5.2f}  "
                      f"IS {row['IS_Sharpe']:5.2f}  OOS {row['OOS_Sharpe']:5.2f}  2x {row['OOS_Sharpe_2x']:5.2f}  "
                      f"lookahead_ok={row['lookahead_ok']}"))
    return pd.DataFrame(rows), curves


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="1-999")
    a = ap.parse_args().ids.split("-")
    lo, hi = int(a[0]), int(a[-1])
    f, hf = E.raw_daily(), E.raw_hourly()
    df, curves = evaluate(lo, hi, f, hf)
    if (lo, hi) != (1, 999):
        return
    import rank
    import report
    df, picks = rank.rank(df, curves, f, hf)
    OUT.mkdir(exist_ok=True)
    df.drop(columns=[c for c in df if c.startswith("_")]).to_csv(OUT / "results.csv", index=False, float_format="%.4f")
    showcase = len(picks) == 0
    if showcase:  # nothing passed every gate: show the 3 best daily bases instead, labelled as not significant
        b = df.attrs["bases"]
        b = b[(b.data == "daily") & ~b.family.str.contains("control")].drop_duplicates("family").head(3)
        picks = df.set_index("id").loc[list(b.rep)].reset_index()
    report.write(df, picks, curves, f, OUT, showcase)
    print("\nPicks:" if not showcase else "\nNo rule passed every gate. Showcase:", ", ".join(picks.id))


if __name__ == "__main__":
    main()
