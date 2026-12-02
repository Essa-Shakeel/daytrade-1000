"""Gap and go on SPY, only inside a VIX regime.

Rule: buy SPY at the open when it gaps up by at least g percent, short it when it gaps down by at least g percent,
and trade only when yesterday's VIX close is in the chosen regime. Exit at the close.
"""
from itertools import product

import numpy as np

from rules.lib import gap, one

NAME = "Gap and go by VIX regime (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = "Classic practitioner rule (continuation conditional on volatility)"
REGIMES = {"below 15": (-np.inf, 15.0), "15-20": (15.0, 20.0), "20-25": (20.0, 25.0),
           "25-30": (25.0, 30.0), "above 30": (30.0, np.inf)}  # VIX in percent points, lower bound inclusive
GRID = [dict(regime=r, g=g) for r, g in product(REGIMES, (0.30, 0.75))]


def signal(d, regime, g):
    lo, hi = REGIMES[regime]
    gp = gap(d)["SPY"] * 100
    go = (gp >= g).astype(float) - (gp <= -g).astype(float)
    vix = d.vix1
    in_regime = (vix >= lo) & (vix < hi)
    return one(d, "SPY", go.where(in_regime, 0.0))
