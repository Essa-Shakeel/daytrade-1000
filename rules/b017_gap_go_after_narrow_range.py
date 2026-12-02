"""Gap after a narrow-range day on SPY.

Rule: when yesterday had the narrowest range of the last n days, buy at the open if the gap is up by at least k
ATR(14), and short if it is down by at least k ATR(14).
"""
from itertools import product

import numpy as np

from rules.lib import gap, gap_atr, nr, one

NAME = "Gap after narrow range (SPY)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = ('Crabel 1990, "Day Trading with Short Term Price Patterns and Opening Range Breakout" (NR4 / NR7)')
GRID = [dict(n=n, k=k) for n, k in product((4, 7), (0.10, 0.20, 0.30, 0.40, 0.50))]


def signal(d, n, k):
    trig = nr(d, n)["SPY"] & (gap_atr(d, 14)["SPY"].abs() >= k)
    pos = np.sign(gap(d)["SPY"]).where(trig, 0.0)
    return one(d, "SPY", pos)
