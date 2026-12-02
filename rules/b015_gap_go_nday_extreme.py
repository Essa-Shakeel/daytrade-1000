"""Open beyond the n-day range on SPY.

Rule: buy at the open when it is above the highest high of the last n days, short when it is below the lowest low
of the last n days (long-only variants skip the short), and exit at the close.
"""
from itertools import product

from rules.lib import nday_high, nday_low, one

NAME = "Open beyond n-day range (SPY)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = "Donchian channel breakout, evaluated at the open (classic practitioner rule)"
GRID = [dict(n=n, side=s) for n, s in product((5, 10, 20, 40, 60), ("both", "long-only"))]


def signal(d, n, side):
    pos = (d.o["SPY"] > nday_high(d, n)["SPY"]).astype(float)
    if side == "both":
        pos -= (d.o["SPY"] < nday_low(d, n)["SPY"]).astype(float)
    return one(d, "SPY", pos)
