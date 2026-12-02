"""Long SPY when implied volatility runs above realised volatility.

Rule: buy SPY at the open when yesterday's VIX close exceeds k times the realised volatility of SPY over the last
w sessions (both in percent points), and sit out otherwise. Exit at the close.
"""
from itertools import product

from rules.lib import one, vol

NAME = "Implied over realised volatility long (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = ('Bollerslev, Tauchen, Zhou 2009, "Expected Stock Returns and Variance Risk Premia", RFS '
          "(timing rule is practitioner)")
GRID = [dict(k=k, w=w) for k, w in product((1.0, 1.1, 1.2, 1.3, 1.5), (10, 21))]


def signal(d, k, w):
    realised = vol(d, w)["SPY"] * 100  # annualised, same units as VIX
    return one(d, "SPY", (d.vix1 > k * realised).astype(float))
