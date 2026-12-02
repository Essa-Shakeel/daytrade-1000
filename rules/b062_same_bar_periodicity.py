"""Same bar periodicity.

Rule: on SPY, take the sign of the average return of intraday bar B over the last n sessions, through yesterday.
Enter at the close of the bar before B and exit at the close of bar B: long if the average is positive, short if it
is negative.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import on_bars, rows

NAME = "Same bar periodicity (SPY)"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = ("Heston, Korajczyk, Sadka 2010, \"Intraday Patterns in the Cross-section of Stock Returns\", Journal of "
          "Finance 65(4), https://doi.org/10.1111/j.1540-6261.2010.01573.x")
GRID = [dict(n=n, bar=b) for n, b in product((5, 10, 20, 40, 60), (7, 2))]


def bar_value(h, field, k):
    """Value of bar k for every session, indexed by session date."""
    sel = (h.bar == k).values
    out = field[sel].copy()
    out.index = pd.DatetimeIndex(h.day.values[sel])
    return out


def place(h, dec, k):
    """Decision made at bar k, active on bar k only: the position earns the move from bar k to the next bar."""
    return dec.where(h.bar == k, 0.0).fillna(0.0)


def signal(h, n, bar):
    ret = bar_value(h, h.c, bar)["SPY"] / bar_value(h, h.c, bar - 1)["SPY"] - 1
    mean = ret.shift(1).rolling(n).mean()
    dec = on_bars(h, np.sign(mean))
    return pd.DataFrame({"SPY": place(h, dec, bar - 1)})
