"""Bond first hour leads SPY.

Rule: r is the TLT move from the previous close to the 10:30 bar close. If abs(r) is at least x percent, take SPY in
the direction s times sign(r) at the 10:30 bar close, and exit at the 16:00 close.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import on_bars, rows

NAME = "Bond first hour leads SPY"
FAMILY = "cross-asset lead-lag"
DATA = "hourly"
SOURCE = ("Practitioner; cross-asset version of Gao, Han, Li, Zhou 2018, \"Market Intraday Momentum\", Journal of "
          "Financial Economics 129(2), https://doi.org/10.1016/j.jfineco.2018.05.009")
GRID = [dict(s=s, x=x) for s, x in product((1, -1), (0.00, 0.10, 0.20, 0.30, 0.50))]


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


def signal(h, s, x):
    r = bar_close(h, 1)["TLT"] / on_bars(h, h.d.c1["TLT"]) - 1
    dec = (s * np.sign(r)).where(r.abs() * 100 >= x, 0.0)
    return pd.DataFrame({"SPY": place(h, dec, 1)})
