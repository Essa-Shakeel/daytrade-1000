"""Shared helpers for rule files. Definitions follow the Conventions block in SPEC.md.

Daily view `d`: d.o = today's open; d.o1 d.h1 d.l1 d.c1 d.v1 = yesterday's bar (PDO, PDH, PDL, PDC, volume);
d.vix1 = yesterday's VIX close; d.idx = trading dates. Everything except d.o is already one day old.
Hourly view `h`: h.o h.h h.l h.c h.v = bars (rows = bar start times, New York); h.bar = 1..7; h.day = session date;
h.full = session has 7 bars; h.d = the daily view.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

DT4 = ["SPY", "QQQ", "IWM", "DIA"]
EQ6 = DT4 + ["EFA", "EEM"]
SECT9 = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU"]
BOND6 = ["TLT", "IEF", "SHY", "LQD", "HYG", "TIP"]
ALL24 = EQ6 + BOND6 + ["GLD", "DBC", "VNQ"] + SECT9


# ---------------------------------------------------------------- daily features (all known at today's open)
def gap(d):
    """Overnight return O_t / C_{t-1} - 1."""
    return d.o / d.c1 - 1


def cc1(d):
    """Yesterday's close-to-close return."""
    return d.c1 / d.c1.shift(1) - 1


def id1(d):
    """Yesterday's open-to-close return."""
    return d.c1 / d.o1 - 1


def on1(d):
    """Yesterday's overnight return."""
    return d.o1 / d.c1.shift(1) - 1


def atr(d, n):
    """Wilder ATR through yesterday."""
    c2 = d.c1.shift(1)
    tr = np.maximum(d.h1 - d.l1, np.maximum((d.h1 - c2).abs(), (d.l1 - c2).abs()))
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def atr_pct(d, n):
    return atr(d, n) / d.c1


def gap_atr(d, n):
    return (d.o - d.c1) / atr(d, n)


def gap_z(d, n):
    g = gap(d)
    return g / g.shift(1).rolling(n).std()


def ibs1(d):
    """Yesterday's internal bar strength; 0.5 when high == low."""
    rng = d.h1 - d.l1
    return ((d.c1 - d.l1) / rng).where(rng > 0, 0.5)


def sma(x, n):
    return x.rolling(n).mean()


def rsi(x, n):
    ch = x.diff()
    up = ch.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-ch.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn)


def vol(d, n):
    """Annualised std of close-to-close returns over the n days ending yesterday."""
    return cc1(d).rolling(n).std() * np.sqrt(252)


def nday_high(d, n):
    return d.h1.rolling(n).max()


def nday_low(d, n):
    return d.l1.rolling(n).min()


def nr(d, n):
    """Yesterday's range is the smallest of the last n days."""
    rng = d.h1 - d.l1
    return rng <= rng.rolling(n).min()


def inside1(d):
    return (d.h1 < d.h1.shift(1)) & (d.l1 > d.l1.shift(1))


# ---------------------------------------------------------------- calendar (dates only, never prices)
def next_day(idx):
    return pd.DatetimeIndex(list(idx[1:]) + [idx[-1] + pd.offsets.BDay(1)])


def prev_day(idx):
    return pd.DatetimeIndex([idx[0] - pd.offsets.BDay(1)] + list(idx[:-1]))


def tdom(idx):
    """Trading day of the month: 1 = first session of the month."""
    s = pd.Series(1, index=idx)
    return s.groupby([idx.year, idx.month]).cumsum()


def tdom_left(idx):
    """Sessions left in the month after today: 0 = last session of the month (the session calendar is public)."""
    month = pd.Series(idx.year * 12 + idx.month, index=idx)
    count = month.map(month.value_counts())
    return count - tdom(idx)


def pre_holiday(idx):
    """Next session is more than one weekday away (a market holiday follows)."""
    return pd.Series(np.busday_count(idx.values.astype("datetime64[D]"),
                                     next_day(idx).values.astype("datetime64[D]")) > 1, index=idx)


def post_holiday(idx):
    return pd.Series(np.busday_count(prev_day(idx).values.astype("datetime64[D]"),
                                     idx.values.astype("datetime64[D]")) > 1, index=idx)


# ---------------------------------------------------------------- portfolio helpers
def one(d, col, x):
    """Weight frame holding series x in a single ticker."""
    return pd.DataFrame({col: x}, index=d.idx if hasattr(d, "idx") else x.index)


def top_n(score, n, gross=1.0):
    """Equal weight on the n highest scores among eligible (non-NaN) columns."""
    r = score.rank(axis=1, ascending=False, method="first")
    w = (r <= n).astype(float)
    return w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0) * gross


def bottom_n(score, n, gross=1.0):
    return top_n(-score, n, gross)


def long_short(score, k):
    """Long the top k, short the bottom k, 0.5 gross per leg; flat unless 2k + 1 tickers are eligible."""
    enough = score.notna().sum(axis=1) >= 2 * k + 1
    return (top_n(score, k, 0.5) - bottom_n(score, k, 0.5)).where(enough, 0.0)


def equal_triggered(mask, sign=1.0):
    """Equal weight (gross 1) across the tickers whose mask is True today."""
    m = mask.fillna(False).astype(float)
    return m.div(m.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0) * sign


# ---------------------------------------------------------------- hourly helpers
def rows(h, cond):
    """Broadcast a per-bar boolean Series across all ticker columns."""
    return pd.DataFrame(np.repeat(cond.values[:, None], h.c.shape[1], axis=1), index=h.c.index, columns=h.c.columns)


def on_bars(h, daily):
    """Broadcast a daily frame/series (one row per session) onto that session's hourly bars."""
    out = daily.reindex(pd.DatetimeIndex(h.day.values))
    out.index = h.c.index
    return out


def opening_range(h, k=1):
    """High and low of bars 1..k, available from the close of bar k on (NaN before)."""
    early, late = rows(h, h.bar <= k), rows(h, h.bar >= k)
    hi = h.h.where(early).groupby(h.day.values).transform("max")
    lo = h.l.where(early).groupby(h.day.values).transform("min")
    return hi.where(late), lo.where(late)


def session_open(h):
    """Today's first hourly open on every bar."""
    return h.o.where(rows(h, h.bar == 1)).groupby(h.day.values).transform("first")


def vwap(h):
    """Cumulative intraday VWAP proxy through each bar."""
    tp = (h.h + h.l + h.c) / 3
    g = h.day.values
    return (tp * h.v).groupby(g).cumsum() / h.v.groupby(g).cumsum()


def first_trigger_hold(h, trig):
    """Keep only the first non-zero trigger of each session and hold it to the close (engine flattens at 16:00)."""
    t = trig.where(trig != 0)
    n = t.notna().astype(int).groupby(h.day.values).cumsum()
    first = t.where(t.notna() & (n == 1))
    return first.groupby(h.day.values).ffill().fillna(0.0)


# ---------------------------------------------------------------- reuse (ensembles)
_MODULES, _WEIGHTS = {}, {}


def variant(base, v, view):
    """Weights of another rule's variant (base id, variant number 1-10) on the same view.

    Cached per (base, variant, history length) because ensembles read hundreds of variants many times over.
    """
    base = int(base)
    key = (base, v, len(view.idx), view.idx[-1])
    if key not in _WEIGHTS:
        if base not in _MODULES:
            p = next(Path(__file__).parent.glob(f"b{base:03d}_*.py"))
            spec = importlib.util.spec_from_file_location(p.stem, p)
            _MODULES[base] = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(_MODULES[base])
        m = _MODULES[base]
        _WEIGHTS[key] = m.signal(view, **m.GRID[v - 1])
    return _WEIGHTS[key].copy()
