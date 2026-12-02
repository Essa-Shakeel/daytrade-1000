"""Scheduled macro announcement days on SPY and TLT.

Rule: the jobs report is taken as the first Friday of each month (rule-based, release-date exceptions ignored).
Trade the jobs Friday, the session before it, or the first session of each month or quarter.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import one, tdom

NAME = "Macro announcement days (SPY, TLT)"
FAMILY = "calendar"
DATA = "daily"
SOURCE = ('Savor & Wilson 2013, "How Much Do Investors Care About Macroeconomic Risk? Evidence from Scheduled '
          'Economic Announcements", JFQA')
DAYS = ["jobs Friday L", "jobs Friday S", "day before jobs Friday L", "first trading day of month L",
        "first trading day of quarter L"]
GRID = [dict(day=day, ticker=t) for day, t in product(DAYS, ("SPY", "TLT"))]


def signal(d, day, ticker):
    idx = d.idx
    jobs = pd.Series((idx.dayofweek == 4) & (idx.day <= 7), index=idx).astype(float)  # first Friday
    before = jobs.shift(-1, fill_value=0.0)
    first_of_month = (tdom(idx) == 1).astype(float)
    first_of_quarter = first_of_month * pd.Series(np.isin(idx.month, [1, 4, 7, 10]), index=idx)
    pos = {
        "jobs Friday L": jobs,
        "jobs Friday S": -jobs,
        "day before jobs Friday L": before,
        "first trading day of month L": first_of_month,
        "first trading day of quarter L": first_of_quarter.astype(float),
    }[day]
    return one(d, ticker, pos)
