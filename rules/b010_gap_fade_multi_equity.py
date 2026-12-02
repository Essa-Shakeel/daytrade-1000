"""Gap fade across a basket of equity ETFs.

Rule: per ticker in the universe, buy at the open after a gap down of at least g percent and short after a gap up of
at least g percent. Active tickers share the book equally, gross 1.
"""
from itertools import product

from rules.lib import DT4, EQ6, gap

NAME = "Gap fade multi-equity"
FAMILY = "gap fade"
DATA = "daily"
SOURCE = ("Branch & Ma 2012, \"Overnight Return, the Invisible Hand Behind Intraday Returns?\", Journal of Applied "
          "Finance, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2294017; Berkman, Koch, Tuttle, Zhang 2012, "
          "\"Paying Attention: Overnight Returns and the Hidden Cost of Buying at the Open\", JFQA")
GRID = [dict(universe=u, g=g) for u, g in product(("DT4", "EQ6"), (0.20, 0.30, 0.50, 0.75, 1.00))]

UNIVERSES = {"DT4": DT4, "EQ6": EQ6}


def signal(d, universe, g):
    gp = gap(d)[UNIVERSES[universe]] * 100
    long = (gp <= -g).astype(float)
    short = (gp >= g).astype(float)
    n_active = (long + short).sum(axis=1)
    return (long - short).div(n_active.where(n_active > 0), axis=0).fillna(0.0)
