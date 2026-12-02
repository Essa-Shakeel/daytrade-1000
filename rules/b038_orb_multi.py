"""Opening range breakout across a basket of ETFs.

Rule: each ticker in the universe runs the one-bar opening range breakout with J bars. Positions are equal weight
across the tickers that are active, and the weights are rescaled whenever a new position is added. Positions are
held to the 16:00 close.
"""
from itertools import product

import numpy as np

from rules.lib import DT4, SECT9, first_trigger_hold, opening_range, rows

NAME = "ORB multi-ETF basket"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = ("Zarattini & Aziz 2023, \"Can Day Trading Really Be Profitable?\" (SSRN, "
          "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4416622), applied across ETFs")
GRID = [dict(universe=u, max_bar=j) for u, j in product(("DT4", "SECT9"), (2, 3, 4, 5, 6))]


def breakout(h, k, first, last):
    """+1 / -1 on the bar whose close first lands above / below the OR(k) range, for bars first..last."""
    hi, lo = opening_range(h, k)
    window = rows(h, (h.bar >= first) & (h.bar <= last))
    return ((h.c > hi) & window).astype(float) - ((h.c < lo) & window).astype(float)


def signal(h, universe, max_bar):
    names = DT4 if universe == "DT4" else SECT9
    pos = first_trigger_hold(h, breakout(h, 1, 2, max_bar)[names])
    active = (pos != 0).sum(axis=1).replace(0, np.nan)
    return pos.div(active, axis=0).fillna(0.0)
