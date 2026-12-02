"""Opening range breakout on the first hour, confirmed by a bar close.

Rule: the opening range is the first hourly bar (09:30-10:30). The first bar from the second hour up to hour J
that closes above the range high is a long entry at that close; a close below the range low is a short.
Positions are held to the 16:00 close.
"""
from itertools import product

from rules.lib import first_trigger_hold, opening_range, rows

NAME = "ORB 1-bar range, close break (SPY, QQQ)"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = ("Crabel 1990, \"Day Trading with Short Term Price Patterns and Opening Range Breakout\"; "
          "Zarattini & Aziz 2023, \"Can Day Trading Really Be Profitable?\" (SSRN, "
          "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4416622)")
GRID = [dict(max_bar=j, ticker=t) for j, t in product((2, 3, 4, 5, 6), ("SPY", "QQQ"))]


def breakout(h, k, first, last):
    """+1 / -1 on the bar whose close first lands above / below the OR(k) range, for bars first..last."""
    hi, lo = opening_range(h, k)
    window = rows(h, (h.bar >= first) & (h.bar <= last))
    return ((h.c > hi) & window).astype(float) - ((h.c < lo) & window).astype(float)


def signal(h, max_bar, ticker):
    return first_trigger_hold(h, breakout(h, 1, 2, max_bar))[[ticker]]
