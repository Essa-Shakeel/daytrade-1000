"""First-hour candle direction, traded at the first hour close.

Rule: r is the return from the day's open to the close of the first hourly bar (a 60-minute proxy of the opening
candle). If r >= x percent, buy at the first hour close; if r <= -x percent, sell short. Exit at the 16:00 close.
"""
from itertools import product

from rules.lib import first_trigger_hold, rows, session_open

NAME = "First-hour direction (SPY, QQQ)"
FAMILY = "opening range breakout"
DATA = "hourly"
SOURCE = ("Zarattini & Aziz 2023, \"Can Day Trading Really Be Profitable?\" (SSRN, "
          "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4416622); 60-minute proxy of the opening candle")
GRID = [dict(x=x, ticker=t) for x, t in product((0.00, 0.10, 0.20, 0.30, 0.50), ("SPY", "QQQ"))]


def signal(h, x, ticker):
    ret = (h.c / session_open(h) - 1) * 100
    first = rows(h, h.bar == 1)
    long = (ret >= x) & first
    short = (ret <= -x) & first & ~long
    return first_trigger_hold(h, long.astype(float) - short.astype(float))[[ticker]]
