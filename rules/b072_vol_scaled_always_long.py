"""Volatility-scaled long SPY every day.

Rule: hold SPY from the open to the close every day, with weight min(1, target / realised intraday volatility),
where realised intraday volatility is the annualised standard deviation of the last n intraday returns.
"""
from itertools import product

import numpy as np

from rules.lib import id1, one

NAME = "Volatility-scaled always long (SPY)"
FAMILY = "volatility regime (control)"
DATA = "daily"
SOURCE = ('Moreira & Muir 2017, "Volatility-Managed Portfolios", Journal of Finance, '
          "applied to the intraday leg")
GRID = [dict(target=t, n=n) for t, n in product((5.0, 7.5, 10.0, 12.5, 15.0), (10, 21))]


def signal(d, target, n):
    intraday = id1(d)["SPY"]  # yesterday's open-to-close return, so nothing from today's session
    sd = intraday.rolling(n).std() * np.sqrt(252)
    w = ((target / 100) / sd).clip(upper=1.0).fillna(0.0)
    return one(d, "SPY", w)
