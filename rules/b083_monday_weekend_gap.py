"""Monday weekend gap on SPY.

Rule: on the first session after a weekend, fade (trade against) or go (trade with) an open gap of at least g percent.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import gap, one

NAME = "Monday weekend gap (SPY)"
FAMILY = "calendar"
DATA = "daily"
SOURCE = ("French 1980, \"Stock Returns and the Weekend Effect\", Journal of Financial Economics, "
          "https://www.sciencedirect.com/science/article/pii/0304405X80900215; gap rule is practitioner")
GRID = [dict(g=g, direction=s) for g, s in product((0.10, 0.20, 0.30, 0.50, 0.75), ("fade", "go"))]


def signal(d, g, direction):
    # A weekend session follows at least 3 calendar days of no trading (Friday to Monday, or a holiday Monday).
    days_since = (pd.Series(d.idx, index=d.idx) - pd.Series(d.idx, index=d.idx).shift(1)).dt.days
    first_after_weekend = days_since >= 3
    gp = gap(d)["SPY"] * 100
    side = np.sign(gp) * (-1.0 if direction == "fade" else 1.0)
    trig = first_after_weekend & (gp.abs() >= g)
    return one(d, "SPY", (side * trig.astype(float)).fillna(0.0))
