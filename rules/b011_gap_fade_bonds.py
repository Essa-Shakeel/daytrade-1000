"""Gap fade on duration ETFs (TLT or IEF).

Rule: buy at the open when the gap is at most -k ATR(14) and short when it is at least +k ATR(14), exit at the close.
"""
from itertools import product

from rules.lib import gap_atr, one

NAME = "Gap fade bonds"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = "Classic practitioner rule applied to duration ETFs"
GRID = [dict(ticker=t, k=k) for t, k in product(("TLT", "IEF"), (0.20, 0.35, 0.50, 0.75, 1.00))]


def signal(d, ticker, k):
    ga = gap_atr(d, 14)[ticker]
    pos = (ga <= -k).astype(float) - (ga >= k).astype(float)
    return one(d, ticker, pos)
