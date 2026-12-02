"""Sector first hour, cross-sectional.

Rule: at the 10:30 bar close, rank the nine sector ETFs by their return from the previous close. Momentum buys the k
highest and shorts the k lowest; reversal does the opposite. 0.5 gross per leg, held to the 16:00 close. The
rank-weighted variant weights each leg by distance of its rank from the middle.
"""
from itertools import product

import pandas as pd

from rules.lib import long_short, on_bars, rows

NAME = "Sector first hour, cross-sectional"
FAMILY = "cross-asset lead-lag"
DATA = "hourly"
SOURCE = ("Heston, Korajczyk, Sadka 2010, \"Intraday Patterns in the Cross-section of Stock Returns\", Journal of "
          "Finance 65(4), https://doi.org/10.1111/j.1540-6261.2010.01573.x (adapted)")
SECT9 = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU"]
GRID = [dict(k=k, dir=d) for k, d in product((1, 2, 3, 4, "rank"), ("momentum", "reversal"))]


def bar_value(h, field, k):
    """Value of bar k for every session, indexed by session date."""
    sel = (h.bar == k).values
    out = field[sel].copy()
    out.index = pd.DatetimeIndex(h.day.values[sel])
    return out


def bar_close(h, k):
    """Close of bar k, shown from bar k onward."""
    return on_bars(h, bar_value(h, h.c, k)).where(rows(h, h.bar >= k))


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


def signal(h, k, dir):
    score = bar_close(h, 1)[SECT9] / on_bars(h, h.d.c1[SECT9]) - 1
    w = rank_weights(score) if k == "rank" else long_short(score, k)
    if dir == "reversal":
        w = -w
    return place(h, w, 1)
