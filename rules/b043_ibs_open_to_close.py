"""Internal bar strength open to close on SPY.

Rule: buy SPY at the open when yesterday's close sat in the bottom x of its range (IBS below x). Short when it sat in
the top x (IBS above 1 - x), unless the variant is long-only. Exit at the close.
"""
from itertools import product

from rules.lib import ibs1, one

NAME = "IBS open to close"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = ("Pagonidis, \"The IBS Effect: Mean Reversion in Equity ETFs\" (NAAIM paper), "
          "https://www.naaim.org/wp-content/uploads/2014/04/00V_Alexander_Pagonidis_The-IBS-Effect-Mean-Reversion-in-Equity-ETFs-1.pdf")
GRID = [dict(x=x, side=s) for x, s in product((0.10, 0.15, 0.20, 0.25, 0.30), ("long-only", "both"))]


def signal(d, x, side):
    ib = ibs1(d)["SPY"]
    pos = (ib < x).astype(float)
    if side == "both":
        pos -= (ib > 1 - x).astype(float)
    return one(d, "SPY", pos)
