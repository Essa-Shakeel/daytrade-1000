"""Relative gap convergence.

Rule: when the first ticker of a pair gaps at least x percent more than the second, sell the first and buy the
second (and the reverse for the opposite gap), half of gross per leg.
"""
from itertools import product

import pandas as pd

from rules.lib import gap

NAME = "Relative gap convergence (pairs at the open)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = ("Gatev, Goetzmann, Rouwenhorst 2006, \"Pairs Trading: Performance of a Relative-Value Arbitrage Rule\", "
          "Review of Financial Studies, https://ideas.repec.org/a/oup/rfinst/v19y2006i3p797-827.html "
          "(intraday convergence version)")
GRID = [dict(x=x, pair=p) for x, p in product((0.10, 0.20, 0.30, 0.40, 0.50), ("QQQ/SPY", "IWM/SPY"))]


def signal(d, x, pair):
    first, second = pair.split("/")
    gp = gap(d) * 100
    diff = gp[first] - gp[second]
    up = (diff >= x).astype(float)
    down = (diff <= -x).astype(float)
    w = pd.DataFrame(0.0, index=d.idx, columns=[first, second])
    w[first] = -0.5 * up + 0.5 * down
    w[second] = 0.5 * up - 0.5 * down
    return w
