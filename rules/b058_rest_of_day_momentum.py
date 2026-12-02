"""Rest of day momentum.

Rule: r is the move from the previous close to the close of bar j. Enter the sign of r at the close of bar j and hold
to the 16:00 close.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import on_bars, rows

NAME = "Rest of day momentum"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = ("Moskowitz, Ooi, Pedersen 2012, \"Time Series Momentum\", Journal of Financial Economics 104(2), "
          "https://ideas.repec.org/a/eee/jfinec/v104y2012i2p228-250.html")
GRID = [dict(j=j, ticker=t) for j, t in product((1, 2, 3, 4, 5), ("SPY", "QQQ"))]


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


def signal(h, j, ticker):
    r = bar_close(h, j)[ticker] / on_bars(h, h.d.c1[ticker]) - 1
    return pd.DataFrame({ticker: place(h, np.sign(r), j)})
