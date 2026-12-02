"""Intraday persistence on SPY and QQQ.

Rule: buy at the open when the mean open-to-close return over the last n sessions is positive, short when it is
negative, and exit at the close.
"""
from itertools import product

import numpy as np

from rules.lib import id1, one

NAME = "Intraday persistence"
FAMILY = "overnight/intraday"
DATA = "daily"
SOURCE = ("Lou, Polk & Skouras 2019, \"A Tug of War: Overnight Versus Intraday Expected Returns\", "
          "Journal of Financial Economics, https://doi.org/10.1016/j.jfineco.2019.03.011")
GRID = [dict(n=n, ticker=t) for n, t in product((5, 10, 21, 63, 126), ("SPY", "QQQ"))]


def signal(d, n, ticker):
    score = id1(d)[ticker].rolling(n).mean()
    return one(d, ticker, np.sign(score).fillna(0.0))
