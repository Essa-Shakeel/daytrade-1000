"""Opening range breakout on the first two hours.

Rule: the opening range is the first two hourly bars (09:30-11:30). The first bar from the third to the sixth hour
that closes outside that range is an entry in the direction of the break, held to the 16:00 close. The short side
is skipped in the long-only variants.
"""
from itertools import product

from rules.lib import first_trigger_hold, opening_range, rows

NAME = "ORB 2-hour range (ETFs)"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = "Crabel 1990, \"Day Trading with Short Term Price Patterns and Opening Range Breakout\" (longer opening range)"
GRID = [dict(ticker=t, side=s)
        for t, s in product(("SPY", "QQQ", "IWM", "DIA", "XLK"), ("both", "long-only"))]


def breakout(h, k, first, last):
    """+1 / -1 on the bar whose close first lands above / below the OR(k) range, for bars first..last."""
    hi, lo = opening_range(h, k)
    window = rows(h, (h.bar >= first) & (h.bar <= last))
    return ((h.c > hi) & window).astype(float) - ((h.c < lo) & window).astype(float)


def signal(h, ticker, side):
    trig = breakout(h, 2, 3, 6)[[ticker]]
    if side == "long-only":
        trig = trig.clip(lower=0.0)
    return first_trigger_hold(h, trig)
