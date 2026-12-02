"""Risk-off open.

Rule: when bonds and gold both gap up while SPY gaps down by at least g percent, fade (buy SPY) or go (short SPY).
"""
from itertools import product

from rules.lib import gap, one

NAME = "Risk-off open (SPY)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = ("Baur & Lucey 2010, \"Is Gold a Hedge or a Safe Haven? An Analysis of Stocks, Bonds and Gold\", "
          "Financial Review, https://doi.org/10.1111/j.1540-6288.2010.00244.x; trading rule is practitioner")
GRID = [dict(direction=d, g=g) for d, g in product(("fade", "go"), (0.0, 0.1, 0.2, 0.3, 0.5))]


def signal(d, direction, g):
    gg = gap(d)
    risk_off = (gg["TLT"] > 0) & (gg["GLD"] > 0) & (gg["SPY"] * 100 <= -g)
    sign = 1.0 if direction == "fade" else -1.0
    return one(d, "SPY", sign * risk_off.astype(float))
