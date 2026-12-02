"""Fixed intraday pairs (control).

Rule: every session, buy the first ticker and short the second at 0.5 gross each, open to close, regardless of
any signal. A baseline for the relative intraday drift between the two ETFs.
"""
import pandas as pd

NAME = "Fixed intraday pairs (control)"
FAMILY = "overnight/intraday (control)"
DATA = "daily"
SOURCE = ("Baseline for relative intraday drift; motivated by Lou, Polk & Skouras 2019, "
          "Journal of Financial Economics")
PAIRS = [("IWM", "SPY"), ("QQQ", "SPY"), ("XLU", "SPY"), ("XLP", "XLY"), ("XLK", "XLE"),
         ("TLT", "SPY"), ("GLD", "SPY"), ("EEM", "EFA"), ("HYG", "LQD"), ("XLF", "XLU")]
GRID = [dict(first=a, second=b) for a, b in PAIRS]


def signal(d, first, second):
    return pd.DataFrame({first: 0.5, second: -0.5}, index=d.idx)
