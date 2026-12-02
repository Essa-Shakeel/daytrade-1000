"""Weak close with no overnight rebound.

Rule: buy at the open when yesterday's close sat in the bottom x of its range and today's open did not gap up
(gap at or below zero). Exit at the close.
"""
from itertools import product

from rules.lib import gap, ibs1, one

NAME = "IBS with no overnight rebound"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = ("Pagonidis, \"The IBS Effect: Mean Reversion in Equity ETFs\" (NAAIM paper), combined with the opening gap, "
          "https://www.naaim.org/wp-content/uploads/2014/04/00V_Alexander_Pagonidis_The-IBS-Effect-Mean-Reversion-in-Equity-ETFs-1.pdf")
GRID = [dict(x=x, ticker=t) for x, t in product((0.10, 0.20, 0.30, 0.40, 0.50), ("SPY", "QQQ"))]


def signal(d, x, ticker):
    pos = ((ibs1(d)[ticker] < x) & (gap(d)[ticker] <= 0)).astype(float)
    return one(d, ticker, pos)
