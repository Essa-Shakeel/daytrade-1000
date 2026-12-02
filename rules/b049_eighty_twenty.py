"""Eighty-twenty reversal on SPY.

Rule: if yesterday opened in the top x percent of its range and closed in the bottom x percent, buy SPY at today's
open. If it opened in the bottom x percent and closed in the top x percent, short it (long-only variants skip the
short). Exit at the close.
"""
from itertools import product

from rules.lib import one

NAME = "Eighty-twenty (SPY)"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = "Raschke & Connors 1995, \"Street Smarts\" (80-20's), entry moved to the open"
GRID = [dict(x=x, side=s) for x, s in product((10, 15, 20, 25, 30), ("long-only", "both"))]


def signal(d, x, side):
    share = x / 100
    rng = d.h1["SPY"] - d.l1["SPY"]
    open_pos = (d.o1["SPY"] - d.l1["SPY"]) / rng  # 0 = yesterday's low, 1 = yesterday's high
    close_pos = (d.c1["SPY"] - d.l1["SPY"]) / rng
    long_day = (open_pos >= 1 - share) & (close_pos <= share)
    short_day = (open_pos <= share) & (close_pos >= 1 - share)
    pos = long_day.astype(float)
    if side == "both":
        pos -= short_day.astype(float)
    return one(d, "SPY", pos)
