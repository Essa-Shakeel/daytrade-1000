"""Random direction on SPY (control).

Rule: each session go long or short SPY at the open by a seeded fair coin, and exit at the close. No signal; this is
the noise floor after costs.
"""
import numpy as np
import pandas as pd

from rules.lib import one

NAME = "Random direction (control)"
FAMILY = "overnight/intraday (control)"
DATA = "daily"
SOURCE = "Null benchmark (no signal)"
GRID = [dict(seed=s) for s in range(1, 11)]

# One draw per calendar weekday, keyed by date: a session's coin does not depend on where the history starts,
# so the truncated-history lookahead check sees identical signals.
CALENDAR = pd.bdate_range("1980-01-01", "2050-12-31")


def signal(d, seed):
    draws = pd.Series(np.random.default_rng(seed).random(len(CALENDAR)), index=CALENDAR).reindex(d.idx)
    return one(d, "SPY", np.sign(0.5 - draws).fillna(0.0))
