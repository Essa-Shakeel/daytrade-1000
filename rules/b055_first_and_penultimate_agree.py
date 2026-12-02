"""First and penultimate half hour agree.

Rule: r1 is the move from the previous close to the 10:30 bar close and r6 is the 14:30-15:30 bar return. If both have
the same non-zero sign, enter that sign at the 15:30 bar close and exit at the 16:00 close.
"""
import numpy as np
import pandas as pd

from rules.lib import on_bars, rows

NAME = "First and penultimate half hour agree"
FAMILY = "momentum intraday"
DATA = "hourly"
SOURCE = ("Gao, Han, Li, Zhou 2018, \"Market Intraday Momentum\", Journal of Financial Economics 129(2), "
          "https://doi.org/10.1016/j.jfineco.2018.05.009")
GRID = [dict(ticker=t) for t in ("SPY", "QQQ", "IWM", "DIA", "EFA", "EEM", "TLT", "GLD", "XLF", "XLK")]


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


def signal(h, ticker):
    r1 = bar_close(h, 1)[ticker] / on_bars(h, h.d.c1[ticker]) - 1
    r6 = bar_close(h, 6)[ticker] / bar_close(h, 5)[ticker] - 1
    s1, s6 = np.sign(r1), np.sign(r6)
    trig = s1.where((s1 == s6) & (s1 != 0), 0.0)
    return pd.DataFrame({ticker: place(h, trig, 6)})
