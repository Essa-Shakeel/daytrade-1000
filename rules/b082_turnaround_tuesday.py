"""Turnaround Tuesday.

Rule: on a Tuesday, buy the ticker when Monday's close-to-close return was at or below minus x percent.
"""
from itertools import product

import pandas as pd

from rules.lib import cc1, one

NAME = "Turnaround Tuesday"
FAMILY = "calendar"
DATA = "daily"
SOURCE = "Classic practitioner rule (Turnaround Tuesday)"
GRID = [dict(x=x, ticker=t) for x, t in product((0.00, 0.25, 0.50, 0.75, 1.00), ("SPY", "QQQ"))]


def signal(d, x, ticker):
    tuesday = pd.Series(d.idx.dayofweek == 1, index=d.idx)
    prev_session = pd.Series(d.idx, index=d.idx).shift(1)
    after_monday = prev_session.dt.dayofweek.eq(0)  # yesterday's bar must be Monday's session
    mon_cc = cc1(d)[ticker] * 100
    pos = (tuesday & after_monday & (mon_cc <= -x)).astype(float)
    return one(d, ticker, pos)
