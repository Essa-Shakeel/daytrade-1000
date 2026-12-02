"""Last half hour follows the first hour on high-volatility days.

Rule: rule 054 with x = 0, traded only when a volatility condition holds on the day. The condition is that VIX at the
previous close is at least a level, or that the first hour range is at least k times its median over the last 20
sessions. Entry at the 15:30 bar close, exit at the 16:00 close.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import on_bars, rows

NAME = "Last half hour high volatility"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = ("Gao, Han, Li, Zhou 2018, \"Market Intraday Momentum\", Journal of Financial Economics 129(2), "
          "https://doi.org/10.1016/j.jfineco.2018.05.009")
CONDS = (("vix", 15), ("vix", 20), ("vix", 25), ("range", 1.0), ("range", 1.5))
GRID = [dict(kind=k, level=lv, ticker=t) for (k, lv), t in product(CONDS, ("SPY", "QQQ"))]


def bar_value(h, field, k):
    """Value of bar k for every session, indexed by session date."""
    sel = (h.bar == k).values
    out = field[sel].copy()
    out.index = pd.DatetimeIndex(h.day.values[sel])
    return out


def bar_close(h, k):
    """Close of bar k, shown from bar k onward."""
    return on_bars(h, bar_value(h, h.c, k)).where(rows(h, h.bar >= k))


def place(h, dec, k, held=True):
    """Decision made at bar k. Held to the 16:00 close, or only on bar k when held is False."""
    mask = rows(h, h.bar == k)[dec.columns] if dec.ndim == 2 else h.bar == k
    out = dec.where(mask, 0.0).fillna(0.0)
    return out.groupby(h.day.values).cumsum() if held else out


def gate(h, kind, level, ticker):
    if kind == "vix":
        return on_bars(h, h.d.vix1) >= level
    # first hour range as a fraction of its close, against the median of the 20 prior sessions
    rng = (bar_value(h, h.h, 1)[ticker] - bar_value(h, h.l, 1)[ticker]) / bar_value(h, h.c, 1)[ticker]
    ratio = rng / rng.shift(1).rolling(20).median()
    return on_bars(h, ratio) >= level


def signal(h, kind, level, ticker):
    r1 = bar_close(h, 1)[ticker] / on_bars(h, h.d.c1[ticker]) - 1
    trig = np.sign(r1).where(gate(h, kind, level, ticker), 0.0)
    return pd.DataFrame({ticker: place(h, trig, 6)})
