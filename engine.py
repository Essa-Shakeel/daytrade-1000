"""Day Trade 1000 engine.

Every trade is flat by the close. Daily rules trade today's open to today's close; hourly rules trade between
hourly bar closes and are forced flat at 16:00. Costs are charged on both sides by ticker tier and order type.

Leak-proof by construction: a daily rule only ever receives today's OPEN plus yesterday's bars, and the
truncation test re-runs every rule on history cut at a past date to prove nothing later was used.
"""
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew

TICKERS = ("SPY QQQ IWM DIA EFA EEM TLT IEF SHY LQD HYG TIP GLD DBC VNQ "
           "XLK XLF XLE XLV XLY XLP XLI XLB XLU").split()
DATA = Path(__file__).parent / "data"  # local cache, gitignored (Yahoo data is not redistributed)
EVAL_START, OOS_START, END = "2003-01-01", "2015-01-01", "2026-11-30"
TIER = {**dict.fromkeys("SPY QQQ IWM DIA".split(), "A"), **dict.fromkeys("SHY TIP DBC".split(), "C")}
COST = {"A": (1.0, 0.5, 1.0), "B": (2.0, 1.0, 2.0), "C": (3.0, 2.0, 3.0)}  # bps per side: open auction, close auction, intraday
MOO, MOC, MKT = (pd.Series({t: COST[TIER.get(t, "B")][i] / 1e4 for t in TICKERS}) for i in range(3))


# ---------------------------------------------------------------- data
def raw_daily():
    p = DATA / "daily.csv"
    if not p.exists():
        import yfinance as yf
        DATA.mkdir(exist_ok=True)
        yf.download(TICKERS + ["^VIX"], start="1993-01-01", end="2026-12-01", auto_adjust=True,
                    progress=False).to_csv(p)
    raw = pd.read_csv(p, header=[0, 1], index_col=0, parse_dates=True)
    days = raw["Close"]["SPY"].dropna().index
    f = {k: raw[k][TICKERS].reindex(days) for k in ("Open", "High", "Low", "Close", "Volume")}
    bad = (f["Open"] > f["High"]) | (f["Open"] < f["Low"]) | (f["Open"] == f["Close"].shift(1))
    f["Open"] = f["Open"].mask(bad)  # unusable opens: no trade that day for that ticker
    f["VIX"] = raw["Close"]["^VIX"].reindex(days).ffill()
    return f


def raw_hourly():
    """Hourly regular-session bars (not dividend-adjusted), America/New_York bar-start timestamps."""
    p = DATA / "hourly.csv"
    if not p.exists():
        import yfinance as yf
        DATA.mkdir(exist_ok=True)
        yf.download(TICKERS, period="730d", interval="1h", auto_adjust=False, progress=False).to_csv(p)
    raw = pd.read_csv(p, header=[0, 1], index_col=0)
    raw.index = pd.to_datetime(raw.index, utc=True).tz_convert("America/New_York")
    return {k: raw[k][TICKERS] for k in ("Open", "High", "Low", "Close", "Volume")}


def daily_view(f, cut=None):
    """What a rule may see on day t: today's open `o`, and yesterday's bar as o1/h1/l1/c1/v1 (row t = day t-1)."""
    if cut is not None:
        f = {k: v[:cut] for k, v in f.items()}
    lag = lambda x: x.shift(1)
    return SimpleNamespace(o=f["Open"], o1=lag(f["Open"]), h1=lag(f["High"]), l1=lag(f["Low"]),
                           c1=lag(f["Close"]), v1=lag(f["Volume"]), vix1=lag(f["VIX"]), idx=f["Close"].index)


def hourly_view(hf, f, cut=None):
    """Hourly bars up to `cut` (a bar start timestamp) plus the daily view for gaps and ATR."""
    if cut is not None:
        hf = {k: v[:cut] for k, v in hf.items()}
        f = {k: v[:pd.Timestamp(cut).date().isoformat()] for k, v in f.items()}
    idx = hf["Close"].index
    day = pd.Series(idx.tz_localize(None).normalize(), index=idx)
    bar = day.groupby(day).cumcount() + 1
    full = day.map(day.value_counts()) == 7  # skip half-days and data holes
    return SimpleNamespace(o=hf["Open"], h=hf["High"], l=hf["Low"], c=hf["Close"], v=hf["Volume"],
                           day=day, bar=bar, full=full, d=daily_view(f))


# ---------------------------------------------------------------- backtests
def _clean(w, index):
    if isinstance(w, pd.Series):
        raise TypeError("signal() must return a DataFrame (dates x tickers)")
    w = w.reindex(index=index, columns=TICKERS).astype(float).fillna(0.0)
    return w.div(w.abs().sum(axis=1).clip(lower=1.0), axis=0)


def daily_backtest(w, f, cost_mult=1.0):
    """Open-to-close day trades. Returns (net daily return, gross daily return, cleaned weights)."""
    w = _clean(w, f["Close"].index)
    ok = f["Open"].notna() & f["Close"].notna()
    rule201 = f["Low"].shift(1) <= 0.9 * f["Close"].shift(2)  # short-sale restriction carries to the next day
    w = w.where(ok, 0.0).mask(rule201 & (w < 0), 0.0)
    r = (f["Close"] / f["Open"] - 1).where(ok, 0.0)
    gross = (w * r).sum(axis=1)
    cost = (w.abs() * (MOO + MOC)).sum(axis=1) * cost_mult
    return gross - cost, gross, w


def hourly_backtest(w, hf, f, cost_mult=1.0):
    """Positions set at a bar close earn the next bar's close-to-close return; flat after the 16:00 close."""
    h = hourly_view(hf, f)
    live = (h.full & (h.bar < 7)).astype(float)
    w = _clean(w, h.c.index).mul(live, axis=0)
    nxt = h.c.groupby(h.day.values).shift(-1)
    r = (nxt / h.c - 1).fillna(0.0)
    prev = w.groupby(h.day.values).shift(1).fillna(0.0)
    trade = (w - prev).abs().mul((h.bar < 7).astype(float), axis=0)
    exit_close = w.abs().mul((h.bar == 6).astype(float), axis=0)  # held into bar 7, closed in the 16:00 auction
    cost = ((trade * MKT).sum(axis=1) + (exit_close * MOC).sum(axis=1)) * cost_mult
    gross = np.log1p((w * r).sum(axis=1)).groupby(h.day.values).sum().pipe(np.expm1)  # compound bars within the day
    cost = cost.groupby(h.day.values).sum()
    return gross - cost, gross, w


# ---------------------------------------------------------------- statistics
def sharpe(r):
    s = r.std()
    return float(r.mean() / s * np.sqrt(252)) if s > 0 else 0.0


def psr(sr_d, sr0_d, n, sk, ku):
    """Probabilistic Sharpe Ratio (Bailey & Lopez de Prado 2012), daily-unit Sharpe."""
    den = np.sqrt(max(1 - sk * sr_d + (ku - 1) / 4 * sr_d ** 2, 1e-12))
    return float(norm.cdf((sr_d - sr0_d) * np.sqrt(n - 1) / den))


def dsr_threshold(sr_ds, n_trials):
    """Expected best daily Sharpe of n_trials skill-less rules (Bailey & Lopez de Prado 2014)."""
    g = 0.5772156649
    v = float(np.var(sr_ds, ddof=1))
    return np.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * np.e)))


def stats(net, gross, w, net2, start, oos, end=END):
    """Headline numbers over [start, end]; in-sample before `oos`, out-of-sample from `oos`."""
    win = lambda x: x[start:end]
    r, g, ww, r2 = win(net), win(gross), win(w), win(net2)
    traded = ww.abs().sum(axis=1) > 0
    notional = ww.abs().values.sum()
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    o = r[oos:]
    sk, ku = (float(skew(o)), float(kurtosis(o, fisher=False))) if o.std() > 0 else (0.0, 3.0)
    return {
        "CAGR": float(eq.iloc[-1] ** (1 / yrs) - 1) if len(r) else np.nan, "Sharpe": sharpe(r),
        "IS_Sharpe": sharpe(r[r.index < oos]), "OOS_Sharpe": sharpe(o), "OOS_Sharpe_2x": sharpe(r2[oos:]),
        "MaxDD": float((eq / eq.cummax() - 1).min()), "Trades": int((ww != 0).values.sum()),
        "OOS_Trades": int((ww[oos:] != 0).values.sum()), "Pct_days": float(traded.mean()),
        "Hit_rate": float((r[traded] > 0).mean()) if traded.any() else np.nan,
        "Gross_bps": float(g.sum() / notional * 1e4) if notional else 0.0,
        "Net_bps": float(r.sum() / notional * 1e4) if notional else 0.0,
        "t_stat": sharpe(o) / np.sqrt(252) * np.sqrt(len(o)),
        "Top10_share": float(r.nlargest(10).sum() / r.sum()) if r.sum() > 0 else np.nan,  # P&L from the 10 best days
        "_sr_d": sharpe(o) / np.sqrt(252), "_skew": sk, "_kurt": ku, "_n": len(o),
    }


def same(a, b, upto):
    a, b = a[:upto], b.reindex_like(a[:upto]).fillna(0.0)
    return bool(np.allclose(a.values, b.values, atol=1e-9))
