"""Volume-confirmed gap on SPY.

Rule: trade in the direction of the gap when the gap is at least g percent and yesterday's volume is above v times
its average over the 20 sessions before yesterday.
"""
from itertools import product

import numpy as np

from rules.lib import gap, one

NAME = "Volume-confirmed gap (SPY)"
FAMILY = "gap continuation"
DATA = "daily"
SOURCE = ('Classic practitioner rule; volume signal as in Gervais, Kaniel, Mingelgrin 2001, '
          '"The High-Volume Return Premium", Journal of Finance (https://doi.org/10.1111/0022-1082.00349)')
GRID = [dict(g=g, v=v) for g, v in product((0.20, 0.30, 0.50, 0.75, 1.00), (1.0, 1.5))]


def signal(d, g, v):
    gp = gap(d)["SPY"] * 100
    avg = d.v1["SPY"].shift(1).rolling(20).mean()
    confirmed = (gp.abs() >= g) & (d.v1["SPY"] > v * avg)
    return one(d, "SPY", np.sign(gp).where(confirmed, 0.0))
