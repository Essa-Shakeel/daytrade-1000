"""Unfiltered overnight reversal (control).

Rule: every day, buy at the open if the overnight gap is negative and short if it is positive, exit at the close.
No threshold, so trading costs decide the result.
"""
import numpy as np

from rules.lib import gap, one

NAME = "Gap fade every day (control)"
FAMILY = "gap fade (control)"
DATA = "daily"
SOURCE = ("Branch & Ma 2012 (unfiltered overnight-intraday reversal), "
          "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2294017")
GRID = [dict(ticker=t) for t in ("SPY", "QQQ", "IWM", "DIA", "EFA", "EEM", "TLT", "GLD", "XLK", "XLF")]


def signal(d, ticker):
    pos = -np.sign(gap(d)[ticker]).fillna(0.0)
    return one(d, ticker, pos)
