"""Monthly options expiration week on SPY and QQQ.

Rule: monthly expiration is the third Friday. Trade the named sessions of the expiration week (or the week after it),
long or short as listed. The expiration Friday is the last session of that week, so a holiday Friday moves it back.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import one

NAME = "Options expiration week (SPY, QQQ)"
FAMILY = "calendar"
DATA = "daily"
SOURCE = ('Stoll & Whaley 1987, "Program Trading and Expiration-Day Effects", Financial Analysts Journal; '
          "opex-week rule is practitioner")
DAYS = ["whole opex week L", "opex Friday L", "opex Monday L", "week after opex S", "quarterly opex Friday L"]
GRID = [dict(day=day, ticker=t) for day, t in product(DAYS, ("SPY", "QQQ"))]


def opex_flags(idx):
    """Return the flag frames: whole expiration week, its first and last session, the week after, quarterly."""
    months = pd.date_range(idx[0].replace(day=1) - pd.DateOffset(months=1), idx[-1], freq="MS")
    third_friday = months + pd.to_timedelta((4 - months.dayofweek) % 7 + 14, unit="D")
    opex_monday = third_friday - pd.to_timedelta(third_friday.dayofweek, unit="D")
    monday_by_month = pd.Series(opex_monday, index=months.to_period("M"))

    session_monday = (idx - pd.to_timedelta(idx.dayofweek, unit="D")).to_numpy()
    month_monday = monday_by_month.reindex(idx.to_period("M")).to_numpy()  # NaT where no month
    this_week = pd.Series(session_monday == month_monday, index=idx)
    next_week = pd.Series(session_monday == month_monday + np.timedelta64(7, "D"), index=idx)

    first = this_week & ~this_week.shift(1, fill_value=False)
    last = this_week & ~this_week.shift(-1, fill_value=False)
    quarterly = last & pd.Series(np.isin(idx.month, [3, 6, 9, 12]), index=idx)
    return {"whole": this_week, "first": first, "last": last, "next": next_week, "quarterly": quarterly}


def signal(d, day, ticker):
    f = opex_flags(d.idx)
    pos = {
        "whole opex week L": f["whole"],
        "opex Friday L": f["last"],
        "opex Monday L": f["first"],
        "week after opex S": -f["next"].astype(float),
        "quarterly opex Friday L": f["quarterly"],
    }[day]
    return one(d, ticker, pos.astype(float))
