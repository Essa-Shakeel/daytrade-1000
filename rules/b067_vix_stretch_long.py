"""VIX stretch long on SPY.

Rule: buy SPY at the open when the VIX close sits at least p percent above its 10-day average on each of the last
days days. Exit at the close.
"""
from itertools import product

from rules.lib import one

NAME = "VIX stretch long (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = "Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (VIX stretches)"
GRID = [dict(p=p, days=d) for p, d in product((5, 10, 15, 20, 25), (1, 3))]


def signal(d, p, days):
    vix = d.vix1  # row t holds VIX close of day t-1
    avg = vix.rolling(10).mean()
    stretched = (vix >= (1 + p / 100) * avg).astype(float)
    pos = (stretched.rolling(days).min() == 1).astype(float)
    return one(d, "SPY", pos)
