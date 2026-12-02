"""High VIX long on SPY.

Rule: buy SPY at the open when yesterday's VIX close was at or above v. Exit at the close.
"""
from rules.lib import one

NAME = "VIX high long (SPY)"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = ("Whaley 2000, \"The Investor Fear Gauge\", Journal of Portfolio Management, "
          "https://www.pm-research.com/content/iijpormgmt/26/3/12; timing rule is practitioner")
GRID = [dict(v=v) for v in (15, 18, 20, 22, 25, 28, 30, 35, 40, 45)]


def signal(d, v):
    return one(d, "SPY", (d.vix1 >= v).astype(float))  # vix1 is yesterday's VIX, in percent points
