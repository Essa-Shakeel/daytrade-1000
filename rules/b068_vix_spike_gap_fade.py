"""VIX spike gap fade on SPY.

Rule: buy SPY at the open after a gap down of at least g percent, but only when yesterday's VIX rose by at least s
percent over the day before. Exit at the close.
"""
from itertools import product

from rules.lib import gap, one

NAME = "VIX spike gap fade (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = ("Nagel 2012, \"Evaporating Liquidity\", Review of Financial Studies, "
          "https://academic.oup.com/rfs/article-abstract/25/7/2005/1602153")
GRID = [dict(g=g, s=s) for g, s in product((0.0, 0.2, 0.4, 0.6, 0.8), (5, 10))]


def signal(d, g, s):
    gp = gap(d)["SPY"] * 100
    vix = d.vix1  # yesterday's VIX; its shift is the day before
    spike = vix / vix.shift(1) - 1
    pos = ((gp <= -g) & (spike >= s / 100)).astype(float)
    return one(d, "SPY", pos)
