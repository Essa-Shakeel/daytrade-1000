"""Gap-down fade in an uptrend (SPY).

Rule: buy SPY at the open after a gap down of at least g percent, but only when yesterday's close is above its
m-day moving average.
"""
from itertools import product

from rules.lib import gap, one, sma

NAME = "Gap-down fade in uptrend (SPY)"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = ("Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" "
          "(buy pullbacks above the 200-day)")
GRID = [dict(g=g, m=m) for g, m in product((0.10, 0.20, 0.30, 0.50, 0.75), (50, 200))]


def signal(d, g, m):
    gp = gap(d)["SPY"] * 100
    uptrend = d.c1["SPY"] > sma(d.c1["SPY"], m)
    pos = ((gp <= -g) & uptrend).astype(float)
    return one(d, "SPY", pos)
