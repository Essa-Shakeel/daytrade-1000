"""Cross-sectional gap continuation across sectors.

Rule: rank the nine sector ETFs by their open gap (or the 60-day gap z-score). Buy the k biggest gap-ups and short
the k biggest gap-downs, 0.5 gross per leg. The rank-weighted variant holds all nine, weighted by centred rank.
"""
from itertools import product

from rules.lib import SECT9, gap, gap_z, long_short

NAME = "Sector gap continuation (cross-section)"
FAMILY = "gap continuation (control)"
DATA = "daily"
SOURCE = "Mirror control for 009"
GRID = [dict(k=k, score=s) for k, s in product((1, 2, 3, 4, "rank-weighted"), ("gap", "gapz60"))]


def signal(d, k, score):
    s = gap(d)[SECT9] if score == "gap" else gap_z(d, 60)[SECT9]
    if k == "rank-weighted":
        return rank_weights(s)
    return long_short(s, k)


def rank_weights(s):
    # centred rank scaled to gross 1, all nine names required: the exact negative of rule 009's rank book
    ok = s.notna().all(axis=1)
    c = s.rank(axis=1, method="first") - 5
    w = c.div(c.abs().sum(axis=1), axis=0)
    return w.where(ok, 0.0)
