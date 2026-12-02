"""Gap fade after a streak of closes (SPY).

Rule: buy SPY at the open after a gap down of at least g percent that follows n consecutive down closes, short it
after a gap up of at least g percent that follows n consecutive up closes. Exit at the close.
"""
from itertools import product

from rules.lib import cc1, gap, one

NAME = "Gap fade after streak (SPY)"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = "Connors-style multiple-days-down, entry moved to the open"
GRID = [dict(n=n, g=g) for n, g in product((1, 2, 3, 4, 5), (0.00, 0.20))]


def signal(d, n, g):
    r = cc1(d)["SPY"]
    down = (r < 0).astype(int).rolling(n).sum() == n
    up = (r > 0).astype(int).rolling(n).sum() == n
    gp = gap(d)["SPY"] * 100
    pos = ((gp <= -g) & down).astype(float) - ((gp >= g) & up).astype(float)
    return one(d, "SPY", pos)
