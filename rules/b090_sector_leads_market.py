"""Sector leads market.

Rule: trade SPY in the direction of a lead sector's n-day return relative to SPY's, through yesterday.
"""
from itertools import product

import numpy as np

from rules.lib import one

NAME = "Sector leads market (sector vs SPY)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = ("Hong, Torous, Valkanov 2007, \"Do Industries Lead Stock Markets?\", Journal of Financial Economics, "
          "https://ideas.repec.org/a/eee/jfinec/v83y2007i2p367-396.html (monthly in the paper; daily adaptation)")
GRID = [dict(lead=s, n=n) for s, n in product(("XLF", "XLK", "XLE", "XLU", "XLY"), (1, 5))]


def signal(d, lead, n):
    ret = d.c1 / d.c1.shift(n) - 1
    rel = ret[lead] - ret["SPY"]
    return one(d, "SPY", np.sign(rel).fillna(0.0))
