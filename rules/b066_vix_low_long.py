"""Low VIX long on SPY.

Rule: buy SPY at the open when yesterday's VIX close was at or below v. Exit at the close.
"""
from rules.lib import one

NAME = "VIX low long (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = "Classic practitioner rule (calm-regime drift); opposite bet to 065"
GRID = [dict(v=v) for v in (11, 12, 13, 14, 15, 16, 17, 18, 20, 22)]


def signal(d, v):
    return one(d, "SPY", (d.vix1 <= v).astype(float))  # vix1 is yesterday's VIX, in percent points
