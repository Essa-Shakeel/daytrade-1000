"""Fade an extended first hour.

Rule: r is the return from today's open to the first hourly close. If the size of r is at least x times the
14-day ATR percent, enter against r at the first hour close. Exit at the 16:00 close.
"""
from itertools import product

import numpy as np

from rules.lib import atr_pct, first_trigger_hold, on_bars, rows, session_open

NAME = "First-hour fade (SPY, QQQ)"
FAMILY = "mean reversion intraday"
DATA = "hourly"
SOURCE = "Classic practitioner rule (fade an extended first hour)"
GRID = [dict(x=x, ticker=t) for x, t in product((0.30, 0.50, 0.75, 1.00, 1.25), ("SPY", "QQQ"))]


def signal(h, x, ticker):
    ret = h.c / session_open(h) - 1
    stretched = ret.abs() >= x * on_bars(h, atr_pct(h.d, 14))
    trig = -np.sign(ret) * (stretched & rows(h, h.bar == 1))
    return first_trigger_hold(h, trig.fillna(0.0))[[ticker]]
