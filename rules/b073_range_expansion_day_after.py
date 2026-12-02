"""Range expansion day on SPY, traded the next day.

Rule: after a day whose range is at least k times the 20-day ATR (measured before that day) and that closed in the
top quarter (IBS >= 0.75) or bottom quarter (IBS <= 0.25) of its range, trade the next session with the expansion
direction (follow) or against it (fade).
"""
from itertools import product

from rules.lib import atr, ibs1, one

NAME = "Range expansion day after (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = "Crabel 1990 (range expansion / contraction)"
GRID = [dict(k=k, side=s) for k, s in product((1.25, 1.50, 1.75, 2.00, 2.50), ("follow", "fade"))]


def signal(d, k, side):
    rng = d.h1["SPY"] - d.l1["SPY"]  # yesterday's range
    prior_atr = atr(d, 20)["SPY"].shift(1)  # ATR(20) through t-2
    ibs = ibs1(d)["SPY"]
    big = rng >= k * prior_atr
    up = (big & (ibs >= 0.75)).astype(float)
    down = (big & (ibs <= 0.25)).astype(float)
    direction = 1.0 if side == "follow" else -1.0
    return one(d, "SPY", direction * (up - down))
