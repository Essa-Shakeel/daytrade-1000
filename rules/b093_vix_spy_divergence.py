"""VIX and price divergence.

Rule: when the ticker closed up yesterday and VIX then rose by at least v percent, short the ticker; when it closed
down and VIX then fell by at least v percent, buy it. VIX is taken at yesterday's close only.
"""
from itertools import product

from rules.lib import cc1, one

NAME = "VIX and price divergence"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = "Classic practitioner rule (price / VIX divergence)"
GRID = [dict(v=v, ticker=t) for v, t in product((0, 2, 3, 5, 8), ("SPY", "QQQ"))]


def signal(d, v, ticker):
    vix = d.vix1
    vix_chg = vix / vix.shift(1) - 1  # VIX at t-1 against VIX at t-2
    thr = v / 100
    cc = cc1(d)[ticker]
    short = (cc > 0) & (vix_chg >= thr)
    long = (cc < 0) & (vix_chg <= -thr)
    return one(d, ticker, long.astype(float) - short.astype(float))
