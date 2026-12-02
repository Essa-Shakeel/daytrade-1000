"""Gap fade on gap z-score (SPY).

Rule: buy SPY at the open when the gap z-score is at most -z and short it when it is at least +z, exit at the close.
"""
from itertools import product

from rules.lib import gap_z, one

NAME = "Gap fade z-score (SPY)"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = ("Classic practitioner rule; overnight-intraday reversal as in Branch & Ma 2012, "
          "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2294017")
GRID = [dict(z=z, n=n) for z, n in product((0.5, 1.0, 1.5, 2.0, 2.5), (20, 60))]


def signal(d, z, n):
    gz = gap_z(d, n)["SPY"]
    pos = (gz <= -z).astype(float) - (gz >= z).astype(float)
    return one(d, "SPY", pos)
