"""Large-gap continuation on bonds and gold.

Rule: trade in the direction of the open gap when its size is at least k ATR(14), one ticker at a time.
"""
from itertools import product

import numpy as np

from rules.lib import gap_atr, one

NAME = "Large-gap continuation (TLT, GLD)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = "Classic practitioner rule applied to bonds and gold"
GRID = [dict(ticker=t, k=k) for t, k in product(("TLT", "GLD"), (0.25, 0.50, 0.75, 1.00, 1.50))]


def signal(d, ticker, k):
    ga = gap_atr(d, 14)[ticker]
    pos = np.sign(ga).where(ga.abs() >= k, 0.0)
    return one(d, ticker, pos)
