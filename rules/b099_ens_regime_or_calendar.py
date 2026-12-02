"""Regime and calendar ensemble on SPY.

Rule: average the SPY positions of every variant of the volatility regime bases 065-071 or the calendar bases
076-080 that trade SPY. When the average is at least tau in size, hold SPY in the direction of its sign.
"""
from itertools import product

import numpy as np

from rules.lib import one, variant

NAME = "Regime or calendar ensemble (SPY)"
FAMILY = "ensembles"
DATA = "daily"
SOURCE = "Signal averaging; Carver 2015, \"Systematic Trading\" (Harriman House)"
BASE_SETS = {"065-071": list(range(65, 72)), "076-080": list(range(76, 81))}
USES = ["065", "066", "067", "068", "069", "070", "071", "076", "077", "078", "079", "080"]
GRID = [dict(bases=b, tau=t) for b, t in product(BASE_SETS, (0.1, 0.2, 0.3, 0.4, 0.5))]


def signal(d, bases, tau):
    pos = []
    for b in BASE_SETS[bases]:
        for v in range(1, 11):
            w = variant(b, v, d).reindex(index=d.idx, columns=["SPY"]).fillna(0)["SPY"]
            if (w != 0).any():
                pos.append(w)
    m = sum(pos) / len(pos)
    return one(d, "SPY", np.sign(m).where(m.abs() >= tau, 0.0))
