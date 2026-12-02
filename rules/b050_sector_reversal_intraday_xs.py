"""Sector reversal at the open, cross-sectional.

Rule: rank the nine SPDR sector ETFs by their return from C(t-n) to today's open. Buy the k weakest and short the k
strongest, half of gross on each leg. Every position is closed at the close.
"""
from itertools import product

from rules.lib import SECT9, long_short

NAME = "Sector reversal intraday, cross-sectional"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = "Lehmann 1990; Jegadeesh 1990, \"Evidence of Predictable Behavior of Security Returns\", Journal of Finance, https://doi.org/10.1111/j.1540-6261.1990.tb05110.x"
GRID = [dict(n=n, k=k) for n, k in product((1, 2, 3, 5, 10), (2, 3))]


def signal(d, n, k):
    # Row t of c1 holds C(t-1), so shifting by n-1 gives C(t-n).
    past = d.c1[SECT9].shift(n - 1)
    ret = d.o[SECT9] / past - 1
    return long_short(-ret, k)  # top of -ret is the weakest sector, which goes long
