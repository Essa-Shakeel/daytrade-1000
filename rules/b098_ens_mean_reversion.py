"""Mean reversion ensemble on SPY.

Rule: average the SPY positions of every variant of the intraday mean reversion bases 042-049 that trade SPY.
When the average is at least tau in size, hold SPY in its direction, at full size or weighted by the average.
"""
from itertools import product

import numpy as np

from rules.lib import one, variant

NAME = "Mean reversion ensemble (SPY)"
FAMILY = "ensembles"
DATA = "daily"
SOURCE = "Signal averaging; Connors & Alvarez 2009, \"Short Term Trading Strategies That Work\" (book, no URL)"
USES = ["042", "043", "044", "045", "046", "047", "048", "049"]
GRID = [dict(tau=t, sizing=s) for t, s in product((0.1, 0.2, 0.3, 0.4, 0.5), ("sign", "proportional"))]


def signal(d, tau, sizing):
    pos = []
    for b in range(42, 50):
        for v in range(1, 11):
            w = variant(b, v, d).reindex(index=d.idx, columns=["SPY"]).fillna(0)["SPY"]
            if (w != 0).any():
                pos.append(w)
    m = sum(pos) / len(pos)
    w = np.sign(m) if sizing == "sign" else m
    return one(d, "SPY", w.where(m.abs() >= tau, 0.0))
