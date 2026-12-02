"""Always long intraday.

Rule: buy at the open and sell at the close every session, for one ticker. This is the intraday leg of buy and hold.
"""
from itertools import product

import pandas as pd

from rules.lib import one

NAME = "Intraday always long"
FAMILY = "overnight/intraday (control)"
DATA = "daily"
SOURCE = ('Cooper, Cliff, Gulen 2008, "Return Differences between Trading and Non-Trading Hours: Like Night and Day" '
          '(SSRN, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1004081); '
          'Kelly & Clark 2011, Journal of Asset Management')
TICKERS = ["SPY", "QQQ", "IWM", "DIA", "EFA", "EEM", "TLT", "GLD", "XLK", "XLE"]
GRID = [dict(ticker=t) for t in TICKERS]


def signal(d, ticker):
    # no position until the ticker has a session open and a prior close to trade against
    live = d.o[ticker].notna() & d.c1[ticker].notna()
    return one(d, ticker, live.astype(float))
