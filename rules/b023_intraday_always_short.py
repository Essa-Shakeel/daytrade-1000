"""Always short intraday.

Rule: sell at the open and buy back at the close every session, for one ticker. Tests whether the weak intraday leg
is shortable after costs.
"""
from itertools import product

from rules.lib import one

NAME = "Intraday always short"
FAMILY = "overnight/intraday (control)"
DATA = "daily"
SOURCE = ('Same as 022 (tests whether the weak intraday leg is shortable after costs); '
          'Cooper, Cliff, Gulen 2008 (SSRN, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1004081)')
TICKERS = ["SPY", "QQQ", "IWM", "DIA", "EFA", "EEM", "TLT", "GLD", "XLK", "XLE"]
GRID = [dict(ticker=t) for t in TICKERS]


def signal(d, ticker):
    live = d.o[ticker].notna() & d.c1[ticker].notna()
    return one(d, ticker, -live.astype(float))
