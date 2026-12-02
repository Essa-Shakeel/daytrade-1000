"""Big down day bounce.

Rule: if yesterday's close-to-close return was at least k times the ATR% (ATR measured through the day before
yesterday), buy at today's open and sell at the close.
"""
from itertools import product

from rules.lib import atr_pct, cc1, one

NAME = "Big down day bounce"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = ("Lehmann 1990; Jegadeesh 1990, \"Evidence of Predictable Behavior of Security Returns\", Journal of Finance, "
          "https://doi.org/10.1111/j.1540-6261.1990.tb05110.x")
GRID = [dict(k=k, ticker=t) for k, t in product((1.0, 1.5, 2.0, 2.5, 3.0), ("SPY", "IWM"))]


def signal(d, k, ticker):
    ret = cc1(d)[ticker]
    # ATR% at row t is ATR through t-1; shifting one row moves it back to t-2, as the rule requires.
    threshold = k * atr_pct(d, 14)[ticker].shift(1)
    pos = (ret <= -threshold).astype(float)
    return one(d, ticker, pos)
