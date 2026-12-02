"""Night and day beta across sector ETFs.

Rule: estimate each sector ETF's beta to SPY from the last n sessions of close-to-close returns. Buy the k lowest-beta
sectors and short the k highest-beta sectors at the open, 0.5 gross per leg, and exit at the close. Beta is only
priced overnight, so the intraday leg is the trade.
"""
from itertools import product

from rules.lib import SECT9, cc1, long_short

NAME = "Night and day beta (sectors)"
FAMILY = "overnight/intraday"
DATA = "daily"
SOURCE = ("Hendershott, Livdan & Rösch 2020, \"Asset Pricing: A Tale of Night and Day\", Journal of Financial Economics, "
          "https://doi.org/10.1016/j.jfineco.2020.06.006")
GRID = [dict(n=n, k=k) for n, k in product((60, 126, 252, 504, 756), (2, 3))]


def signal(d, n, k):
    cc = cc1(d)
    spy = cc["SPY"]
    beta = cc[SECT9].rolling(n).cov(spy).div(spy.rolling(n).var(), axis=0)
    return long_short(-beta, k)
