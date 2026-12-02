"""Gap in the direction of the trend on SPY.

Rule: buy at the open when SPY gaps up by at least g percent and yesterday's close is above its m-day moving
average. Short on a gap down of at least g percent with yesterday's close below the average.
"""
from itertools import product

from rules.lib import gap, one, sma

NAME = "Trend-aligned gap (SPY)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = "Classic practitioner rule (gap in the direction of the trend)"
GRID = [dict(g=g, m=m) for g, m in product((0.10, 0.20, 0.30, 0.50, 0.75), (20, 200))]


def signal(d, g, m):
    gp = gap(d)["SPY"] * 100
    close = d.c1["SPY"]
    avg = sma(close, m)
    pos = ((gp >= g) & (close > avg)).astype(float) - ((gp <= -g) & (close < avg)).astype(float)
    return one(d, "SPY", pos)
