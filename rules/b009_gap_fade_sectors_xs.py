"""Cross-sectional gap fade across sector ETFs.

Rule: at the open, rank the nine sector ETFs on the gap (or gap z-score) and buy the k lowest while shorting the k
highest, 0.5 gross per leg. The rank-weighted version holds all nine with weights proportional to the centred rank.
"""
from itertools import product

from rules.lib import SECT9, gap, gap_z, long_short

NAME = "Gap fade sectors cross-section"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = ("Lehmann 1990, \"Fads, Martingales, and Market Efficiency\", Quarterly Journal of Economics, "
          "https://www.jstor.org/stable/2937816")
GRID = [dict(k=k, sig=s) for k, s in product((1, 2, 3, 4, "rank"), ("gap", "gapZ60"))]


def signal(d, k, sig):
    score = (gap(d) if sig == "gap" else gap_z(d, 60))[SECT9]
    if k != "rank":
        return long_short(-score, k)
    # long the lowest signals, short the highest; centred ranks sum to zero across the nine names
    ok = score.notna().all(axis=1)
    x = 5 - score.rank(axis=1, method="first")
    w = x.div(x.abs().sum(axis=1), axis=0)
    return w.where(ok, 0.0)
