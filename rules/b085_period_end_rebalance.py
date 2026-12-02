"""Month and quarter end SPY/TLT rebalancing.

Rule: in the last n sessions of a month or quarter, bet against the period-to-date SPY minus TLT return,
long TLT and short SPY when SPY has outperformed, the reverse when it has underperformed.
"""
from itertools import product

import numpy as np
import pandas as pd

NAME = "Period-end rebalance (SPY vs TLT)"
FAMILY = "calendar"
DATA = "daily"
SOURCE = ("Etula, Rinne, Suominen, Vaittinen 2020, \"Dash for Cash: Monthly Market Impact of Institutional "
          "Liquidity Needs\", Review of Financial Studies, https://academic.oup.com/rfs/article/33/1/75/5494694")
GRID = [dict(n=n, period=p) for n, p in product((1, 2, 3, 4, 5), ("month", "quarter"))]


def _period_key(idx, period):
    if period == "month":
        return idx.year * 12 + idx.month
    return idx.year * 4 + (idx.month - 1) // 3


def signal(d, n, period):
    key = pd.Series(_period_key(d.idx, period), index=d.idx)
    grp = key.groupby(key)
    left = grp.transform("size") - grp.cumcount() - 1  # sessions left in the period, 0 = last session
    last_n = (left < n).astype(float)
    # Period-to-date through yesterday: yesterday's close against the close before the period started.
    ptd = d.c1 / d.c1.groupby(key).transform("first") - 1
    side = np.sign(ptd["SPY"] - ptd["TLT"])
    w = pd.DataFrame({"SPY": -0.5 * side, "TLT": 0.5 * side}, index=d.idx)
    return w.mul(last_n, axis=0).fillna(0.0)
