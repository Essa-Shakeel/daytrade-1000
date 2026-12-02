"""Fade partial gaps only (SPY or QQQ).

Rule: short at the open after an up gap of at least g percent that opens at or below yesterday's high, buy after a
down gap of at least g percent that opens at or above yesterday's low. Full gaps are skipped.
"""
from itertools import product

from rules.lib import gap, one

NAME = "Gap fade partial"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = "Classic practitioner rule (partial vs full gaps)"
GRID = [dict(g=g, ticker=t) for g, t in product((0.10, 0.15, 0.20, 0.30, 0.50), ("SPY", "QQQ"))]


def signal(d, g, ticker):
    gp = gap(d)[ticker] * 100
    long = (gp <= -g) & (d.o[ticker] >= d.l1[ticker])
    short = (gp >= g) & (d.o[ticker] <= d.h1[ticker])
    pos = long.astype(float) - short.astype(float)
    return one(d, ticker, pos)
