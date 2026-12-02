"""Sectors into the close, cross-sectional.

Rule: at the 15:30 bar close, rank the nine sector ETFs by their return from the reference price, which is the previous
close or today's open. Buy the k highest and short the k lowest, 0.5 gross per leg, and exit at the 16:00 close. The
rank-weighted variant weights each leg by distance of its rank from the middle.
"""
from itertools import product

import pandas as pd

from rules.lib import long_short, on_bars, rows

NAME = "Sectors into close, cross-sectional"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = ("Heston, Korajczyk, Sadka 2010, \"Intraday Patterns in the Cross-section of Stock Returns\", Journal of "
          "Finance 65(4), https://doi.org/10.1111/j.1540-6261.2010.01573.x; Gao, Han, Li, Zhou 2018")
SECT9 = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU"]
GRID = [dict(k=k, ref=r) for k, r in product((1, 2, 3, 4, "rank"), ("prev", "open"))]


def bar_value(h, field, k):
    """Value of bar k for every session, indexed by session date."""
    sel = (h.bar == k).values
    out = field[sel].copy()
    out.index = pd.DatetimeIndex(h.day.values[sel])
    return out


def place(h, dec, k, held=True):
    """Decision made at bar k. Held to the 16:00 close, or only on bar k when held is False."""
    mask = rows(h, h.bar == k)[dec.columns] if dec.ndim == 2 else h.bar == k
    out = dec.where(mask, 0.0).fillna(0.0)
    return out.groupby(h.day.values).cumsum() if held else out


def rank_weights(score):
    """Legs weighted by rank distance from the middle, 0.5 gross per leg."""
    mid = (score.count(axis=1) + 1) / 2
    c = score.rank(axis=1).sub(mid, axis=0)
    pos, neg = c.clip(lower=0), (-c).clip(lower=0)
    w = 0.5 * pos.div(pos.sum(axis=1), axis=0) - 0.5 * neg.div(neg.sum(axis=1), axis=0)
    return w.fillna(0.0)


def signal(h, k, ref):
    close6 = bar_value(h, h.c, 6)[SECT9]
    if ref == "prev":
        base = h.d.c1[SECT9].reindex(close6.index)
    else:
        base = bar_value(h, h.o, 1)[SECT9]
    score = close6 / base - 1
    w = rank_weights(score) if k == "rank" else long_short(score, k)
    return place(h, on_bars(h, w), 6)
