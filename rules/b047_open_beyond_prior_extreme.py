"""Open beyond the prior day's range on SPY.

Rule: if today opens more than k ATR(14) below yesterday's low, buy at the open. If it opens more than k ATR(14)
above yesterday's high, short at the open (long-only variants skip the short). Exit at the close.
"""
from itertools import product

from rules.lib import atr, one

NAME = "Open beyond prior extreme (SPY)"
FAMILY = "mean reversion intraday"
DATA = "daily"
SOURCE = "Williams 1999 (\"Oops\" pattern), simplified: entry at the open, no re-cross trigger"
GRID = [dict(k=k, side=s) for k, s in product((0.0, 0.1, 0.2, 0.3, 0.5), ("long-only", "both"))]


def signal(d, k, side):
    # Distances in ATR units, so the test is the same as O < PDL - k x ATR(14).
    a = atr(d, 14)["SPY"]
    below = (d.o["SPY"] - d.l1["SPY"]) / a < -k
    above = (d.o["SPY"] - d.h1["SPY"]) / a > k
    pos = below.astype(float)
    if side == "both":
        pos -= above.astype(float)
    return one(d, "SPY", pos)
