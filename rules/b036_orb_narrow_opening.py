"""Opening range breakout only after a quiet first hour.

Rule: as the one-bar opening range breakout with J = 5, traded only if today's first-hour range is at most q times
the mean first-hour range of the last n sessions. The first-hour range is known at the first bar close, so the
filter uses no later data.
"""
from itertools import product

from rules.lib import first_trigger_hold, on_bars, rows, opening_range

NAME = "ORB after narrow first hour (SPY)"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = "Crabel 1990, \"Day Trading with Short Term Price Patterns and Opening Range Breakout\" (contraction before expansion)"
GRID = [dict(q=q, n=n) for q, n in product((0.5, 0.6, 0.7, 0.8, 1.0), (10, 20))]


def breakout(h, k, first, last):
    """+1 / -1 on the bar whose close first lands above / below the OR(k) range, for bars first..last."""
    hi, lo = opening_range(h, k)
    window = rows(h, (h.bar >= first) & (h.bar <= last))
    return ((h.c > hi) & window).astype(float) - ((h.c < lo) & window).astype(float)


def signal(h, q, n):
    first_range = (h.h["SPY"] - h.l["SPY"]).where(h.bar == 1).groupby(h.day.values).first()
    ratio = first_range / first_range.shift(1).rolling(n).mean()
    narrow = on_bars(h, ratio <= q).fillna(False).astype(float)
    return first_trigger_hold(h, breakout(h, 1, 2, 5)[["SPY"]].mul(narrow, axis=0))
