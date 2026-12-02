"""Opening range breakout on SPY with a bar-close stop.

Rule: as the one-bar opening range breakout with J = 5 (entry on a bar close in hours 2-5 beyond the first-hour
range), traded only when the range is at least w times the 14-day ATR percent of the prior close. The stop is the
range midpoint or the opposite side of the range; the position exits at the first bar close beyond the stop, or
at the 16:00 close. One entry per day.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import atr_pct, on_bars, one, opening_range

NAME = "ORB with close stop (SPY)"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = ("Fisher 2002, \"The Logical Trader\" (ACD opening-range method), bar-close version")
GRID = [dict(stop=s, width=w) for s, w in product(("midpoint", "opposite"), (0.0, 0.2, 0.3, 0.4, 0.5))]


def signal(h, stop, width):
    hi, lo = (x["SPY"].to_numpy() for x in opening_range(h, 1))
    c = h.c["SPY"].to_numpy()
    bar = h.bar.to_numpy()
    day = h.day.to_numpy()
    prev_close = on_bars(h, h.d.c1["SPY"]).to_numpy()
    atrp = on_bars(h, atr_pct(h.d, 14)["SPY"]).to_numpy()
    mid = (hi + lo) / 2
    pos = np.zeros(len(c))
    for s in np.unique(day):
        ix = np.flatnonzero(day == s)
        side, level, decided = 0, np.nan, False
        for i in ix:
            if side == 0:
                if decided or not (2 <= bar[i] <= 5):
                    continue
                if not (hi[i] - lo[i]) / prev_close[i] >= width * atrp[i]:
                    decided = True  # range too narrow today, no trade
                    continue
                if c[i] > hi[i]:
                    side, level = 1, (mid[i] if stop == "midpoint" else lo[i])
                elif c[i] < lo[i]:
                    side, level = -1, (mid[i] if stop == "midpoint" else hi[i])
                if side:
                    decided = True
            elif (side > 0 and c[i] < level) or (side < 0 and c[i] > level):
                side = 0
            pos[i] = side
    return one(h, "SPY", pd.Series(pos, index=h.c.index))
