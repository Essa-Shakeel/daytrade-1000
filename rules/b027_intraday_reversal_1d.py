"""One-day intraday reversal on SPY and IWM.

Rule: if yesterday's open-to-close move was at least x percent in size, trade against it today: buy after a down
day, short after an up day. Exit at the close.
"""
from itertools import product

import numpy as np

from rules.lib import id1, one

NAME = "Intraday reversal (1 day)"
FAMILY = "overnight/intraday"
DATA = "daily"
SOURCE = ("Lehmann 1990, \"Fads, Martingales, and Market Efficiency\", Quarterly Journal of Economics "
          "(short-term reversal), applied to the intraday leg, https://doi.org/10.2307/2937816")
GRID = [dict(x=x, ticker=t) for x, t in product((0.00, 0.25, 0.50, 0.75, 1.00), ("SPY", "IWM"))]


def signal(d, x, ticker):
    ret = id1(d)[ticker]
    pos = (-np.sign(ret)).where(ret.abs() * 100 >= x, 0.0)
    return one(d, ticker, pos.fillna(0.0))
