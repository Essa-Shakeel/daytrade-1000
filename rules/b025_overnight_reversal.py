"""Overnight reversal on SPY and QQQ.

Rule: sell at the open when the mean overnight return over the last n sessions, today's gap included, is positive,
buy when it is negative, and exit at the close.
"""
from itertools import product

import numpy as np

from rules.lib import gap, one

NAME = "Overnight reversal"
FAMILY = "overnight/intraday"
DATA = "daily"
SOURCE = ("Lou, Polk & Skouras 2019, \"A Tug of War: Overnight Versus Intraday Expected Returns\", "
          "Journal of Financial Economics, https://doi.org/10.1016/j.jfineco.2019.03.011")
GRID = [dict(n=n, ticker=t) for n, t in product((5, 10, 21, 63, 126), ("SPY", "QQQ"))]


def signal(d, n, ticker):
    score = gap(d)[ticker].rolling(n).mean()
    return one(d, ticker, -np.sign(score).fillna(0.0))
