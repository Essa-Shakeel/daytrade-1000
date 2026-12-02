"""Pooled gap ensemble on SPY.

Rule: average the SPY positions of every variant of the gap fade bases and the gap continuation bases together.
When the average is at least tau in size, hold SPY in its direction, either at full size or weighted by the average.
"""
from itertools import product

import numpy as np

from rules.lib import one, variant

NAME = "Gap fade vs go ensemble (SPY)"
FAMILY = "ensembles"
DATA = "daily"
SOURCE = "Signal averaging across opposing gap rules; Carver 2015, \"Systematic Trading\" (Harriman House)"
FADE = [1, 2, 3, 4, 5, 7, 8]
GO = [13, 15, 16, 17, 19]
USES = ["001", "002", "003", "004", "005", "007", "008", "013", "015", "016", "017", "019"]
GRID = [dict(tau=t, sizing=s) for t, s in product((0.05, 0.10, 0.15, 0.20, 0.30), ("sign", "proportional"))]


def signal(d, tau, sizing):
    pos = [variant(b, v, d).reindex(index=d.idx, columns=["SPY"]).fillna(0)["SPY"]
           for b in FADE + GO for v in range(1, 11)]
    m = sum(pos) / len(pos)
    w = np.sign(m) if sizing == "sign" else m
    return one(d, "SPY", w.where(m.abs() >= tau, 0.0))
