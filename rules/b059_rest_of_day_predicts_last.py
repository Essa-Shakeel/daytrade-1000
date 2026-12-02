"""Rest of day predicts last half hour.

Rule: r is the move from the previous close to the 15:30 bar close. If abs(r) is at least x percent, enter the sign of
r at the 15:30 bar close and exit at the 16:00 close.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import on_bars, rows

NAME = "Rest of day predicts last half hour"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = ("Baltussen, Da, Lammers, Martens 2021, \"Hedging Demand and Market Intraday Momentum\", Journal of "
          "Financial Economics 142(1), https://doi.org/10.1016/j.jfineco.2021.04.029")
GRID = [dict(x=x, ticker=t) for x, t in product((0.00, 0.25, 0.50, 0.75, 1.00), ("SPY", "QQQ"))]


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


def signal(h, x, ticker):
    r = bar_close(h, 6)[ticker] / on_bars(h, h.d.c1[ticker]) - 1
    trig = np.sign(r).where(r.abs() * 100 >= x, 0.0)
    return pd.DataFrame({ticker: place(h, trig, 6)})
