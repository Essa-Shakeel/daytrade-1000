"""Opening range breakout only after a daily setup day.

Rule: as the one-bar opening range breakout with J = 5, traded only if yesterday matched the setup: NR4, NR7,
inside day, NR4 and inside day, or no filter.
"""
from itertools import product

import pandas as pd

from rules.lib import first_trigger_hold, inside1, nr, on_bars, opening_range, rows

NAME = "ORB after setup day (SPY, QQQ)"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = "Crabel 1990, \"Day Trading with Short Term Price Patterns and Opening Range Breakout\" (NR4, NR7, inside-day setups)"
GRID = [dict(setup=s, ticker=t) for s, t in
        product(("NR4", "NR7", "inside day", "NR4 and inside day", "none"), ("SPY", "QQQ"))]


def breakout(h, k, first, last):
    """+1 / -1 on the bar whose close first lands above / below the OR(k) range, for bars first..last."""
    hi, lo = opening_range(h, k)
    window = rows(h, (h.bar >= first) & (h.bar <= last))
    return ((h.c > hi) & window).astype(float) - ((h.c < lo) & window).astype(float)


def signal(h, setup, ticker):
    d = h.d
    nr4, nr7, ins = nr(d, 4), nr(d, 7), inside1(d)
    flags = {"NR4": nr4, "NR7": nr7, "inside day": ins, "NR4 and inside day": nr4 & ins,
             "none": pd.DataFrame(True, index=nr4.index, columns=nr4.columns)}
    ok = on_bars(h, flags[setup][[ticker]]).fillna(False).astype(float)
    return first_trigger_hold(h, breakout(h, 1, 2, 5)[[ticker]] * ok)
