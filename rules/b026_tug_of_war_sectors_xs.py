"""Cross-sectional tug of war across sector ETFs.

Rule: rank the nine SPDR sector ETFs on their mean intraday or overnight return over the last n sessions. Intraday
signal: buy the three strongest intraday, short the three weakest. Overnight signal: short the three strongest
overnight (today's gap included), buy the three weakest. Each leg is 0.5 gross and every position is closed at the
close.
"""
from itertools import product

from rules.lib import SECT9, gap, id1, long_short

NAME = "Tug of war sectors (cross-sectional)"
FAMILY = "overnight/intraday"
DATA = "daily"
SOURCE = ("Lou, Polk & Skouras 2019, \"A Tug of War: Overnight Versus Intraday Expected Returns\", "
          "Journal of Financial Economics, https://doi.org/10.1016/j.jfineco.2019.03.011; Bogousslavsky 2021, "
          "\"The Cross-Section of Intraday and Overnight Returns\", Journal of Financial Economics, "
          "https://doi.org/10.1016/j.jfineco.2020.07.020")
GRID = [dict(n=n, mode=m) for n, m in product((5, 21, 63, 126, 252), ("past-intraday", "past-overnight"))]


def signal(d, n, mode):
    if mode == "past-intraday":
        return long_short(id1(d)[SECT9].rolling(n).mean(), 3)
    return -long_short(gap(d)[SECT9].rolling(n).mean(), 3)
