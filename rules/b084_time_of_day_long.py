"""Time-of-day long on SPY.

Rule: buy SPY for one fixed window of the session, every day, and sell at the window's last bar close. The entry is
the previous bar's close. A window that starts at H1 would need the 09:30 open, which the hourly engine cannot book,
so its position starts at the H1 close.
"""
import numpy as np
import pandas as pd

from rules.lib import one

NAME = "Time-of-day long (SPY)"
FAMILY = "calendar (control)"
DATA = "hourly"
SOURCE = ("Wood, McInish, Ord 1985, \"An Investigation of Transactions Data for NYSE Stocks\", Journal of Finance "
          "(https://doi.org/10.1111/j.1540-6261.1985.tb04996.x); Harris 1986")
GRID = [dict(window=w) for w in ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H1-H2", "H3-H5", "H6-H7")]


def signal(h, window):
    parts = [int(p[1:]) for p in window.split("-")]
    start, end = parts[0], parts[-1]
    bar = h.bar.to_numpy()
    held = (bar >= max(start - 1, 1)) & (bar <= end - 1)
    return one(h, "SPY", pd.Series(held.astype(float), index=h.c.index))
