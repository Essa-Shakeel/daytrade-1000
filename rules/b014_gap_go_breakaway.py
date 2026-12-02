"""Breakaway gap on SPY and QQQ.

Rule: buy at the open when it is above yesterday's high by a gap of at least k ATR(14), short when it is below
yesterday's low by at least k ATR(14). Only full gaps count.
"""
from itertools import product

from rules.lib import gap_atr, one

NAME = "Breakaway gap (SPY, QQQ)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = 'Edwards & Magee, "Technical Analysis of Stock Trends" (breakaway gaps)'
GRID = [dict(k=k, ticker=t) for k, t in product((0.00, 0.25, 0.50, 0.75, 1.00), ("SPY", "QQQ"))]


def signal(d, k, ticker):
    ga = gap_atr(d, 14)[ticker]
    up = (d.o[ticker] > d.h1[ticker]) & (ga >= k)
    dn = (d.o[ticker] < d.l1[ticker]) & (ga <= -k)
    return one(d, ticker, up.astype(float) - dn.astype(float))
