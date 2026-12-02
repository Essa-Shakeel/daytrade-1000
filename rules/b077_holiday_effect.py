"""Holiday effect on SPY and IWM.

Rule: buy at the open on the sessions named relative to US market holidays: the day before a holiday, two sessions
before one, the day after, both sides of a holiday, or the early-close half-days.
"""
from itertools import product

import pandas as pd

from rules.lib import post_holiday, pre_holiday, one

NAME = "Holiday effect"
FAMILY = "calendar"
DATA = "daily"
SOURCE = 'Ariel 1990, "High Stock Returns before Holidays", Journal of Finance'
DAYS = ["day before", "2 days before", "day after", "day before and day after", "half-days only"]
GRID = [dict(day=day, ticker=t) for day, t in product(DAYS, ("SPY", "IWM"))]


def half_days(idx):
    """Approximate NYSE early closes: day after Thanksgiving, Dec 24 and Jul 3, when those dates are sessions."""
    dates = []
    for y in range(idx.year.min(), idx.year.max() + 1):
        nov1 = pd.Timestamp(y, 11, 1)
        first_thu = nov1 + pd.Timedelta(days=(3 - nov1.dayofweek) % 7)
        dates += [first_thu + pd.Timedelta(days=22), pd.Timestamp(y, 12, 24), pd.Timestamp(y, 7, 3)]
    return pd.Series(idx.isin(pd.DatetimeIndex(dates)), index=idx)


def signal(d, day, ticker):
    idx = d.idx
    pre = pre_holiday(idx).astype(bool)
    post = post_holiday(idx).astype(bool)
    pre2 = pre.shift(-1, fill_value=False).astype(bool)
    named = {
        "day before": pre,
        "2 days before": pre2,
        "day after": post,
        "day before and day after": pre | post,
        "half-days only": half_days(idx),
    }[day]
    return one(d, ticker, named.astype(float))
