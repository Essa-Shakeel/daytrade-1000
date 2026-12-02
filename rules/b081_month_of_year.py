"""Halloween indicator: trade by calendar month on SPY and IWM.

Rule: hold the ticker from the open to the close on every session of the named months, long or short as listed.
"""
from itertools import product

import pandas as pd

from rules.lib import one

NAME = "Month of year"
FAMILY = "calendar (control)"
DATA = "daily"
SOURCE = ('Bouman & Jacobsen 2002, "The Halloween Indicator", American Economic Review; '
          "Rozeff & Kinney 1976, JFE")
MONTHS = {
    "January L": ({1}, 1),
    "November-April L": ({11, 12, 1, 2, 3, 4}, 1),
    "May-October L": ({5, 6, 7, 8, 9, 10}, 1),
    "September S": ({9}, -1),
    "December L": ({12}, 1),
}
GRID = [dict(months=m, ticker=t) for m, t in product(MONTHS, ("SPY", "IWM"))]


def signal(d, months, ticker):
    members, sign = MONTHS[months]
    on = pd.Series(d.idx.month.isin(members), index=d.idx)
    return one(d, ticker, sign * on.astype(float))
