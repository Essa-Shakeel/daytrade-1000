"""Gap and first hour agree.

Rule: g is today's overnight gap and r is the move from today's open to the 10:30 bar close. If sign(g) == sign(r) and
both abs values are at least x percent, enter that sign at the 10:30 bar close and exit at the 16:00 close.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import gap, on_bars, rows

NAME = "Gap and first hour agree"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = "Practitioner rule (gap confirmed by the first hour); no verified citation"
GRID = [dict(x=x, ticker=t) for x, t in product((0.00, 0.10, 0.20, 0.30, 0.40), ("SPY", "QQQ"))]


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
    g = on_bars(h, gap(h.d)[ticker])
    r = bar_close(h, 1)[ticker] / on_bars(h, bar_value(h, h.o, 1)[ticker]) - 1
    sg, sr = np.sign(g), np.sign(r)
    ok = (sg == sr) & (sg != 0) & (g.abs() * 100 >= x) & (r.abs() * 100 >= x)
    return pd.DataFrame({ticker: place(h, sg.where(ok, 0.0), 1)})
