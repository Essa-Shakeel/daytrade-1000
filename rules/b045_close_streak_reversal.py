"""Close streak reversal on SPY.

Rule: after n down closes in a row, buy SPY at today's open and sell at the close. After n up closes in a row,
short it (long-only variants skip the short).
"""
from itertools import product

from rules.lib import cc1, one

NAME = "Close streak reversal (SPY)"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = "Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\""
GRID = [dict(n=n, side=s) for n, s in product((2, 3, 4, 5, 6), ("long-only", "both"))]


def signal(d, n, side):
    ret = cc1(d)["SPY"]  # row t holds the close-to-close return of day t-1
    down = (ret < 0).astype(float).rolling(n).sum() == n
    up = (ret > 0).astype(float).rolling(n).sum() == n
    pos = down.astype(float)
    if side == "both":
        pos -= up.astype(float)
    return one(d, "SPY", pos)
