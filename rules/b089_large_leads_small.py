"""Large caps lead small caps.

Rule: follow the sign of SPY's n-day return through yesterday, either by holding IWM outright or by a
SPY/IWM spread (long IWM, short SPY when the sign is positive).
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import one

NAME = "Large leads small (SPY to IWM)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = ("Lo & MacKinlay 1990, \"When Are Contrarian Profits Due to Stock Market Overreaction?\", "
          "Review of Financial Studies, https://www.jstor.org/stable/2962020")
GRID = [dict(n=n, mode=m) for n, m in product((1, 2, 3, 5, 10), ("outright", "spread"))]


def signal(d, n, mode):
    spy = d.c1["SPY"]
    s = np.sign(spy / spy.shift(n) - 1).fillna(0.0)
    if mode == "outright":
        return one(d, "IWM", s)
    return pd.DataFrame({"IWM": 0.5 * s, "SPY": -0.5 * s}, index=d.idx)
