"""Gap fade after an exhaustion move (SPY).

Rule: short SPY at the open when yesterday's close-to-close move was at least k ATR% up and today's gap is at least
g percent up; buy when yesterday's move was at least k ATR% down and today's gap is at least g percent down.
"""
from itertools import product

from rules.lib import atr_pct, cc1, gap, one

NAME = "Gap fade exhaustion (SPY)"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = "Edwards & Magee, \"Technical Analysis of Stock Trends\" (exhaustion gaps)"
GRID = [dict(k=k, g=g) for k, g in product((0.50, 0.75, 1.00, 1.25, 1.50), (0.10, 0.30))]


def signal(d, k, g):
    cc = cc1(d)["SPY"]
    ap = atr_pct(d, 14)["SPY"]
    gp = gap(d)["SPY"] * 100
    long = (cc <= -k * ap) & (gp <= -g)
    short = (cc >= k * ap) & (gp >= g)
    pos = long.astype(float) - short.astype(float)
    return one(d, "SPY", pos)
