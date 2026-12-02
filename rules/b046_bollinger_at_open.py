"""Bollinger band reversal at the open on SPY.

Rule: bands are built from closes through yesterday. Buy SPY at the open when the open is below the lower band,
short it when the open is above the upper band, and exit at the close.
"""
from itertools import product

from rules.lib import one

NAME = "Bollinger at open (SPY)"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = "Bollinger 2001, \"Bollinger on Bollinger Bands\""
GRID = [dict(n=n, k=k) for n, k in product((10, 20), (1.0, 1.5, 2.0, 2.5, 3.0))]


def signal(d, n, k):
    close = d.c1["SPY"]  # row t holds the close of day t-1, so the bands stop at yesterday
    mid = close.rolling(n).mean()
    sd = close.rolling(n).std()
    o = d.o["SPY"]
    pos = (o < mid - k * sd).astype(float) - (o > mid + k * sd).astype(float)
    return one(d, "SPY", pos)
