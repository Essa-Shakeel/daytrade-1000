"""US leads international.

Rule: when yesterday's SPY intraday move is at least x percent in size, trade the ticker in the direction of it.
"""
from itertools import product

import numpy as np

from rules.lib import id1, one

NAME = "US leads international (SPY to EFA/EEM)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = ("Rapach, Strauss, Zhou 2013, \"International Stock Return Predictability: What Is the Role of the "
          "United States?\", Journal of Finance, https://doi.org/10.1111/jofi.12041")
GRID = [dict(x=x, ticker=t) for x, t in product((0.00, 0.25, 0.50, 0.75, 1.00), ("EFA", "EEM"))]


def signal(d, x, ticker):
    spy_id = id1(d)["SPY"] * 100
    pos = np.sign(spy_id).where(spy_id.abs() >= x, 0.0)
    return one(d, ticker, pos.fillna(0.0))
