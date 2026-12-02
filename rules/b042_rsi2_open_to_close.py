"""RSI(2) oversold open to close on SPY.

Rule: buy SPY at the open when the two-day RSI of yesterday's close is below x, optionally only while yesterday's
close is above its 200-day average. Exit at the close.
"""
from itertools import product

from rules.lib import one, rsi, sma

NAME = "RSI(2) open to close"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = ("Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (book; holding cut to one session)")
GRID = [dict(x=x, trend_filter=f) for x, f in product((5, 10, 15, 20, 30), ("on", "off"))]


def signal(d, x, trend_filter):
    close = d.c1["SPY"]
    cond = rsi(close, 2) < x
    if trend_filter == "on":
        cond &= close > sma(close, 200)
    return one(d, "SPY", cond.astype(float))
