"""Bond trend leads SPY.

Rule: trade SPY with (s = +1) or against (s = -1) the sign of TLT's n-day return through yesterday.
"""
from itertools import product

import numpy as np

from rules.lib import one

NAME = "Bonds lead stocks (TLT to SPY)"
FAMILY = "cross-asset lead-lag"
DATA = "daily"
SOURCE = ("Connolly, Stivers, Sun 2005, \"Stock Market Uncertainty and the Stock-Bond Return Relation\", "
          "Journal of Financial and Quantitative Analysis, "
          "https://ideas.repec.org/a/cup/jfinqa/v40y2005i01p161-194_00.html; timing rule is practitioner")
GRID = [dict(n=n, s=s) for n, s in product((1, 2, 3, 5, 10), (1, -1))]


def signal(d, n, s):
    tlt = d.c1["TLT"]
    ret = tlt / tlt.shift(n) - 1
    return one(d, "SPY", (s * np.sign(ret)).fillna(0.0))
