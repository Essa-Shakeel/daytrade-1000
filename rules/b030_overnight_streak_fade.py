"""Overnight streak fade on SPY and QQQ.

Rule: after n consecutive positive overnight returns, short at the open; after n consecutive negative overnight
returns, buy at the open. Today's gap is the last return in the streak. Exit at the close.
"""
from itertools import product

from rules.lib import gap, one

NAME = "Overnight streak fade"
FAMILY = "overnight/intraday"
DATA = "daily"
SOURCE = ("Aboody, Even-Tov, Lehavy & Trueman 2018, \"Overnight Returns and Firm-Specific Investor Sentiment\", "
          "Journal of Financial and Quantitative Analysis (adapted to index ETFs), "
          "https://www.cambridge.org/core/product/identifier/S0022109017000989/type/journal_article")
GRID = [dict(n=n, ticker=t) for n, t in product((2, 3, 4, 5, 6), ("SPY", "QQQ"))]


def signal(d, n, ticker):
    g = gap(d)[ticker]
    up = (g > 0).astype(float).rolling(n).sum() == n
    down = (g < 0).astype(float).rolling(n).sum() == n
    return one(d, ticker, down.astype(float) - up.astype(float))
