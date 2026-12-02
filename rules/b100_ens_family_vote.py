"""Family vote on SPY.

Rule: each of seven families of daily rules votes with the sign of the average SPY position of its SPY variants.
When at least a families vote the same way and no family votes the other way, hold SPY in that direction, at full
size or weighted by the net votes out of seven.
"""
from itertools import product

import numpy as np
import pandas as pd

from rules.lib import one, variant

NAME = "Family vote (SPY)"
FAMILY = "ensembles"
DATA = "daily"
SOURCE = ("Forecast combination; Timmermann 2006, \"Forecast Combinations\", Handbook of Economic Forecasting, "
          "vol. 1, Elsevier. https://econpapers.repec.org/RePEc:eee:ecofch:1-04")
FAMILIES = {
    "gap fade": list(range(1, 12)),
    "gap continuation": [13, 14, 15, 16, 17, 19, 20, 21],
    "overnight/intraday": [24, 25, 26, 27, 28, 30],
    "mean reversion": list(range(42, 51)),
    "volatility regime": [65, 66, 67, 68, 69, 70, 71, 73, 74],
    "calendar": [76, 77, 78, 79, 80, 82, 83, 85],
    "cross-asset": list(range(86, 94)),
}
USES = [f"{b:03d}" for bases in FAMILIES.values() for b in bases]
GRID = [dict(a=a, sizing=s) for a, s in product((2, 3, 4, 5, 6), ("sign", "proportional"))]


def _family_vote(d, bases):
    pos = []
    for b in bases:
        for v in range(1, 11):
            w = variant(b, v, d).reindex(index=d.idx, columns=["SPY"]).fillna(0)["SPY"]
            if (w != 0).any():
                pos.append(w)
    if not pos:
        return pd.Series(0.0, index=d.idx)
    return np.sign(sum(pos) / len(pos))


def signal(d, a, sizing):
    votes = pd.DataFrame({fam: _family_vote(d, bases) for fam, bases in FAMILIES.items()}, index=d.idx)
    longs = (votes > 0).sum(axis=1)
    shorts = (votes < 0).sum(axis=1)
    go_long = (longs >= a) & (shorts == 0)
    go_short = (shorts >= a) & (longs == 0)
    if sizing == "sign":
        w = go_long.astype(float) - go_short.astype(float)
    else:
        w = ((longs - shorts) / len(FAMILIES)).where(go_long | go_short, 0.0)
    return one(d, "SPY", w)
