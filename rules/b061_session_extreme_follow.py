"""Session extreme follow (control).

Rule: at the close of bar j, buy if that close is the highest close of the session so far and above the previous
close; short if it is the lowest close of the session so far and below the previous close. Exit at the 16:00 close.
"""
from itertools import product

import pandas as pd

from rules.lib import on_bars, rows

NAME = "Session extreme follow (control)"
FAMILY = "momentum intraday (control)"
DATA = "hourly"
SOURCE = ("Marshall, Cahan, Cahan 2008, \"Does Intraday Technical Analysis in the U.S. Equity Market Have Value?\", "
          "Journal of Empirical Finance 15(2), 199-210, https://ideas.repec.org/a/eee/empfin/v15y2008i2p199-210.html")
GRID = [dict(j=j, ticker=t) for j, t in product((2, 3, 4, 5, 6), ("SPY", "QQQ"))]


def place(h, dec, k, held=True):
    """Decision made at bar k. Held to the 16:00 close, or only on bar k when held is False."""
    mask = rows(h, h.bar == k)[dec.columns] if dec.ndim == 2 else h.bar == k
    out = dec.where(mask, 0.0).fillna(0.0)
    return out.groupby(h.day.values).cumsum() if held else out


def signal(h, j, ticker):
    c = h.c[ticker]
    prev = on_bars(h, h.d.c1[ticker])
    day = h.day.values
    hi = c.groupby(day).cummax()
    lo = c.groupby(day).cummin()
    dec = ((c == hi) & (c > prev)).astype(float) - ((c == lo) & (c < prev)).astype(float)
    return pd.DataFrame({ticker: place(h, dec, j)})
