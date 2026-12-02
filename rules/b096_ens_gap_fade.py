"""Gap fade ensemble on SPY.

Rule: average the SPY positions (+1, 0, -1) of every variant of the chosen gap fade bases. When the average is at
least tau in size, hold SPY in the direction of its sign for the day, otherwise stay flat.
"""
from itertools import product

import numpy as np

from rules.lib import one, variant

NAME = "Gap fade ensemble (SPY)"
FAMILY = "ensembles"
DATA = "daily"
SOURCE = "Signal averaging; Carver 2015, \"Systematic Trading\" (Harriman House)"
USES = ["001", "002", "003", "004", "005", "006", "007", "008"]
BASE_SETS = {"001-003": [1, 2, 3], "001-008": [1, 2, 3, 4, 5, 6, 7, 8]}
GRID = [dict(bases=b, tau=t) for b, t in product(BASE_SETS, (0.1, 0.2, 0.3, 0.4, 0.5))]


def signal(d, bases, tau):
    members = []
    for b in BASE_SETS[bases]:
        for v in range(1, 11):
            if b == 6 and v % 2 == 0:
                continue  # 006 pairs each gap with SPY then QQQ, so even variants trade QQQ
            w = variant(b, v, d).reindex(index=d.idx, columns=["SPY"]).fillna(0)["SPY"]
            members.append(np.sign(w))
    m = sum(members) / len(members)
    pos = np.sign(m).where(m.abs() >= tau, 0.0)
    return one(d, "SPY", pos)
