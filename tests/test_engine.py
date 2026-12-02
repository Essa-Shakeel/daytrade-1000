"""Hand-worked checks for the engine. Run: python tests/test_engine.py  (or python -m pytest tests)"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402


def frames(o, h, l, c):
    idx = pd.bdate_range("2020-01-06", periods=len(c))
    mk = lambda x: pd.DataFrame({t: x if t == "SPY" else np.nan for t in E.TICKERS}, index=idx, dtype=float)
    return {"Open": mk(o), "High": mk(h), "Low": mk(l), "Close": mk(c), "Volume": mk([1e6] * len(c)),
            "VIX": pd.Series(20.0, index=idx)}


def test_view_hides_today():
    f = frames([100, 102, 99], [101, 103, 100], [99, 101, 98], [100.5, 102.5, 99.5])
    d = E.daily_view(f)
    assert d.o["SPY"].iloc[2] == 99           # today's open is visible
    assert d.c1["SPY"].iloc[2] == 102.5        # yesterday's close sits on today's row
    assert not hasattr(d, "c") and not hasattr(d, "h")


def test_open_to_close_with_costs():
    f = frames([100, 100], [102, 102], [99, 99], [101, 99])
    w = pd.DataFrame({"SPY": [1.0, -1.0]}, index=f["Close"].index)
    net, gross, _ = E.daily_backtest(w, f)
    # long day: +1%; short day: +1%; SPY pays 1.0 bp at the open and 0.5 bp at the close
    assert np.allclose(gross.values, [0.01, 0.01])
    assert np.allclose(net.values, [0.01 - 0.00015, 0.01 - 0.00015])


def test_rule_201_blocks_short():
    f = frames([100, 89, 89, 88], [101, 90, 90, 89], [99, 85, 88, 87], [100, 88, 89, 88])
    w = pd.DataFrame({"SPY": -1.0}, index=f["Close"].index)
    _, _, ww = E.daily_backtest(w, f)
    # day 1 low 85 <= 0.9 x 100, so a short on day 2 is skipped
    assert ww["SPY"].iloc[2] == 0 and ww["SPY"].iloc[3] == -1


def test_hourly_hold_to_close():
    day = pd.Timestamp("2025-03-04 09:30", tz="America/New_York")
    idx = pd.DatetimeIndex([day + pd.Timedelta(hours=k) for k in range(7)])
    px = [100, 101, 102, 102, 103, 104, 105.0]
    mk = lambda x: pd.DataFrame({t: x if t == "SPY" else np.nan for t in E.TICKERS}, index=idx, dtype=float)
    hf = {"Open": mk(px), "High": mk(px), "Low": mk(px), "Close": mk(px), "Volume": mk([1e5] * 7)}
    f = frames([100], [105], [100], [105])
    f = {k: v.set_axis(pd.DatetimeIndex(["2025-03-04"])) for k, v in f.items()}
    w = pd.DataFrame({"SPY": [0, 1, 1, 1, 1, 1, 1.0]}, index=idx)  # long from bar 2's close; bar 7 is forced flat
    net, gross, _ = E.hourly_backtest(w, hf, f)
    assert np.isclose(gross.iloc[0], 105 / 101 - 1)
    assert np.isclose(net.iloc[0], 105 / 101 - 1 - 0.0001 - 0.00005)  # market order in, close auction out


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("engine tests ok")
