"""VWAP reversion on SPY.

Rule: at the close of hourly bar j, compare the close with the cumulative VWAP proxy. If the gap is at least dev
times the 14-day ATR percent, enter against it. Exit at the first bar close on the other side of VWAP, or at the
16:00 close. One entry per day.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import atr_pct, on_bars, one, vwap

NAME = "VWAP reversion (SPY)"
FAMILY = "mean reversion intraday"
DATA = "hourly"
SOURCE = "Classic practitioner rule (VWAP mean reversion)"
GRID = [dict(dev=d, j=j) for d, j in product((0.20, 0.30, 0.40, 0.50, 0.75), (3, 5))]


def signal(h, dev, j):
    c = h.c["SPY"].to_numpy()
    vw = vwap(h)["SPY"].to_numpy()
    atrp = on_bars(h, atr_pct(h.d, 14)["SPY"]).to_numpy()
    bar = h.bar.to_numpy()
    day = h.day.to_numpy()
    gap = c / vw - 1
    pos = np.zeros(len(c))
    for s in np.unique(day):
        ix = np.flatnonzero(day == s)
        side = 0
        for i in ix:
            if side == 0:
                if bar[i] == j and abs(gap[i]) >= dev * atrp[i]:
                    side = -int(np.sign(gap[i]))
            elif (side > 0 and c[i] >= vw[i]) or (side < 0 and c[i] <= vw[i]):
                side = 0
            pos[i] = side
    return one(h, "SPY", pd.Series(pos, index=h.c.index))
