"""Large-gap continuation across a basket.

Rule: for each ticker in the basket, trade in the direction of the open gap when the gap is at least k ATR(14).
Equal weight across the tickers that trigger today.
"""
from itertools import product

import numpy as np

from rules.lib import DT4, SECT9, equal_triggered, gap_atr

NAME = "Large-gap continuation (basket)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = "Classic practitioner rule (large-gap continuation)"
GRID = [dict(universe=u, k=k) for u, k in product(("DT4", "SECT9"), (0.50, 0.75, 1.00, 1.50, 2.00))]


def signal(d, universe, k):
    tickers = DT4 if universe == "DT4" else SECT9
    ga = gap_atr(d, 14)[tickers]
    trig = ga.abs() >= k
    return equal_triggered(trig) * np.sign(ga).fillna(0.0)
