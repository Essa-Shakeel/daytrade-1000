"""Credit leads equity.

Rule: trade the ticker in the direction of the spread between HYG and LQD n-day returns through yesterday.
"""
from itertools import product

import numpy as np

from rules.lib import one

NAME = "Credit leads equity (HYG-LQD)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = "Classic practitioner rule (credit spread leads equities)"
GRID = [dict(n=n, ticker=t) for n, t in product((1, 2, 3, 5, 10), ("SPY", "IWM"))]


def signal(d, n, ticker):
    ret = d.c1 / d.c1.shift(n) - 1
    spread = ret["HYG"] - ret["LQD"]
    return one(d, ticker, np.sign(spread).fillna(0.0))
