"""Long on one weekday only.

Rule: buy at the open and sell at the close on a single named weekday, flat on the other four.
"""
from itertools import product

import pandas as pd

from rules.lib import one

NAME = "Day of week long"
FAMILY = "calendar (control)"
DATA = "daily"
SOURCE = ('French 1980, "Stock Returns and the Weekend Effect", JFE; Harris 1986, "A Transaction Data Study of '
          'Weekly and Intradaily Patterns in Stock Returns", JFE')
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
GRID = [dict(weekday=w, ticker=t) for w, t in product(WEEKDAYS, ("SPY", "IWM"))]


def signal(d, weekday, ticker):
    on = d.idx.dayofweek == WEEKDAYS.index(weekday)
    return one(d, ticker, pd.Series(on.astype(float), index=d.idx))
