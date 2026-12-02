"""Gap fade on gapATR (SPY).

Rule: buy SPY at the open when the gap down is at least k ATR(n) and short it when the gap up is at least k ATR(n),
exit at the close.
"""
from itertools import product

from rules.lib import gap_atr, one

NAME = "Gap fade ATR (SPY)"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = "Classic practitioner rule (ATR-normalised gap fade)"
GRID = [dict(k=k, n=n) for k, n in product((0.20, 0.35, 0.50, 0.75, 1.00), (10, 20))]


def signal(d, k, n):
    ga = gap_atr(d, n)["SPY"]
    pos = (ga <= -k).astype(float) - (ga >= k).astype(float)
    return one(d, "SPY", pos)
