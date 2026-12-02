"""Turn of the month.

Rule: buy at the open on sessions inside a window around month-end. Position -1 is the last session of a month,
-2 the one before it, and so on; +1 is the first session of the next month, +2 the second, and so on.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import one, tdom, tdom_left

NAME = "Turn of the month"
FAMILY = "calendar"
DATA = "daily"
SOURCE = ('Ariel 1987, "A Monthly Effect in Stock Returns", JFE; Lakonishok & Smidt 1988, RFS; '
          'Etula, Rinne, Suominen, Vaittinen 2020, "Dash for Cash", RFS')
WINDOWS = [(-1, 3), (-1, 1), (-2, 3), (-3, 3), (1, 3)]
GRID = [dict(lo=lo, hi=hi, ticker=t) for (lo, hi), t in product(WINDOWS, ("SPY", "IWM"))]


def month_position(idx):
    """-1 = last session of the month, +1 = first; days in the first half count forward, the rest back."""
    first = tdom(idx)
    back = -(tdom_left(idx) + 1)
    return first.where(first <= 10, back)


def signal(d, lo, hi, ticker):
    pos = month_position(d.idx)
    inside = (pos >= lo) & (pos <= hi)
    return one(d, ticker, pd.Series(inside.astype(float), index=d.idx))
