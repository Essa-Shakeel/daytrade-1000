"""Gap fade on SPY, filtered by the VIX regime.

Rule: buy SPY at the open after a gap down of at least g percent and short it after a gap up of at least g percent,
exit at the close. Trade only when yesterday's VIX close is inside the regime. Bounds are lower-inclusive and
upper-exclusive.
"""
from itertools import product

import numpy as np

from rules.lib import gap, one

NAME = "Gap fade by VIX regime (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = ("Nagel 2012, \"Evaporating Liquidity\", Review of Financial Studies, "
          "https://academic.oup.com/rfs/article-abstract/25/7/2005/1602153")
REGIMES = {
    "below 15": (-np.inf, 15),
    "15-20": (15, 20),
    "20-25": (20, 25),
    "25-30": (25, 30),
    "above 30": (30, np.inf),
}
GRID = [dict(regime=r, g=g) for r, g in product(REGIMES, (0.20, 0.50))]


def signal(d, regime, g):
    lo, hi = REGIMES[regime]
    vix = d.vix1
    in_regime = (vix >= lo) & (vix < hi)
    gp = gap(d)["SPY"] * 100
    pos = (gp <= -g).astype(float) - (gp >= g).astype(float)
    return one(d, "SPY", pos.where(in_regime, 0.0))
