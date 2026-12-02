"""Gap-up fade in a downtrend (SPY).

Rule: short SPY at the open after a gap up of at least g percent, but only when yesterday's close is below its
m-day moving average.
"""
from itertools import product

from rules.lib import gap, one, sma

NAME = "Gap-up fade in downtrend (SPY)"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = "Mirror of 004 (classic practitioner rule)"
GRID = [dict(g=g, m=m) for g, m in product((0.10, 0.20, 0.30, 0.50, 0.75), (50, 200))]


def signal(d, g, m):
    gp = gap(d)["SPY"] * 100
    downtrend = d.c1["SPY"] < sma(d.c1["SPY"], m)
    pos = -((gp >= g) & downtrend).astype(float)
    return one(d, "SPY", pos)
