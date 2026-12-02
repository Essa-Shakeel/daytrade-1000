"""Fade or follow the gap, chosen by the volatility regime.

Rule: if the 10-day volatility is above the 60-day volatility, fade the gap (buy gap-downs, short gap-ups); otherwise
go with it (buy gap-ups, short gap-downs). Gap threshold g in percent, both sides. Exit at the close.
"""
from itertools import product

from rules.lib import gap, one, vol

NAME = "Vol regime gap switch"
FAMILY = "volatility regime"
DATA = "daily"
SOURCE = "Classic practitioner rule (regime switch between reversal and continuation)"
GRID = [dict(g=g, ticker=t) for g, t in product((0.10, 0.20, 0.30, 0.50, 0.75), ("SPY", "QQQ"))]


def signal(d, g, ticker):
    gp = gap(d)[ticker] * 100
    go = (gp >= g).astype(float) - (gp <= -g).astype(float)  # rule 013 position
    short_vol, long_vol = vol(d, 10)[ticker], vol(d, 60)[ticker]
    fade = short_vol > long_vol
    valid = short_vol.notna() & long_vol.notna()
    pos = go.where(~fade, -go).where(valid, 0.0)  # fading the gap flips the rule 013 position
    return one(d, ticker, pos)
