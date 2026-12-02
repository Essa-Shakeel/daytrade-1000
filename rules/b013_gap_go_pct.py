"""Gap and go on SPY.

Rule: buy SPY at the open when it gaps up by at least g percent, short it when it gaps down by at least g
percent (long-only variants skip the short), and exit at the close.
"""
from itertools import product

from rules.lib import gap, one

NAME = "Gap and go (SPY)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = 'Classic practitioner rule ("gap and go")'
GRID = [dict(g=g, side=s) for g, s in product((0.30, 0.50, 0.75, 1.00, 1.50), ("both", "long-only"))]


def signal(d, g, side):
    gp = gap(d)["SPY"] * 100
    pos = (gp >= g).astype(float)
    if side == "both":
        pos -= (gp <= -g).astype(float)
    return one(d, "SPY", pos)
