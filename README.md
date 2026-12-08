# Day Trade 1000

1000 day-trading algorithms, every one flat by the close, tested on real market data with realistic costs and a correction for testing 1000 things at once.

The 1000 algorithms are 100 base rules, each run with 10 parameter settings that were fixed before any backtest. The rules come from published research (Lehmann, Lou-Polk-Skouras, Gao-Han-Li-Zhou, Nagel, Etula et al., Crabel, Connors and others) and from well-known practitioner setups: gap fades, opening-range breakouts, intraday momentum, VIX regimes, calendar effects and cross-asset signals.

**The short answer: none of them is a proven edge.** No rule passes every test in [SPEC.md](SPEC.md). A few have held up for 20 years with small, steady profits, and they are shown below with their weaknesses next to them.

![Three day-trading rules vs SPY](results/top3_equity.png)

## Results at a glance

| | |
|---|---|
| Algorithms | 1000 (100 base rules x 10 settings) |
| Tested so far | 950: 730 on daily bars (2003-2026), 220 on hourly bars (2024-2026) |
| Waiting for minute data | 50 (5 rules that need 1-minute bars) |
| Errors / lookahead failures | 0 / 0 |
| Daily rules with a positive edge before costs | 60% |
| ... after costs | 43% |
| Positive out-of-sample Sharpe (2015-2026), after costs | 286 of 730 |
| ... and still positive at double costs | 203 of 730 |
| Base rules that pass every gate | 0 |
| Best Deflated Sharpe Ratio (bar is 0.95) | 0.017 |

One line puts all of this in context. Since 2003, $10,000 in SPY bought and held grew to about $128,000. The same $10,000 used to buy SPY at every open and sell at every close shrank to about $7,700. Nearly all of the stock market's return in this period came overnight, while day traders are flat. That is the hill every rule here has to climb.

## Three rules worth a look

The best daily rule from each of the three strongest families, picked by in-sample results only. None is statistically significant after 1000 trials.

| | CAGR | Sharpe | Max DD | In-sample Sharpe | Out-of-sample Sharpe | Out-of-sample, 2x costs | Days in market | Net per trade | P&L from best 10 days |
|---|---|---|---|---|---|---|---|---|---|
| [DT-027-08 Intraday reversal (IWM)](rules/b027_intraday_reversal_1d.py) | 7.7% | 0.56 | -35.2% | 0.64 | 0.48 | 0.35 | 45% | 7.6 bp | 39% |
| [DT-085-01 Month-end rebalance (SPY vs TLT)](rules/b085_period_end_rebalance.py) | 1.6% | 0.88 | -2.6% | 0.87 | 0.90 | 0.74 | 5% | 13.6 bp | 41% |
| [DT-068-08 VIX spike gap fade (SPY)](rules/b068_vix_spike_gap_fade.py) | 1.6% | 0.46 | -6.1% | 0.56 | 0.40 | 0.39 | 1% | 61.5 bp | 98% |

**DT-027-08 Intraday reversal.** If IWM (small caps) moved at least 0.75% from open to close yesterday, take the opposite side today from the open to the close. Source: Lehmann 1990, short-term reversal, applied to the intraday leg. Caveat: it is a bet on rebounds after panics. Its 10 best days produced 39% of its profit, and 2008, 2020 and 2025 produced 85%. It lost money in 9 of 24 years, including 2003-2005 and 2022-2024.

**DT-085-01 Month-end rebalance.** On the last trading day of each month, if stocks (SPY) beat long bonds (TLT) so far that month, go 50% short SPY and 50% long TLT for the day, and the reverse if bonds won. The idea is that pension funds and balanced funds rebalance at month end and push prices the other way. Source: Etula, Rinne, Suominen and Vaittinen 2020, "Dash for Cash", Review of Financial Studies. This is the most stable rule in the study: Sharpe 0.87 before 2015 and 0.90 after, positive in 17 of 24 years. Caveat: it trades one day a month, so the annual return is small (1.6%), and the quarter-end versions of the same idea failed out-of-sample.

**DT-068-08 VIX spike gap fade.** Buy SPY at the open when it gaps down at least 0.6% after the VIX jumped at least 10% the day before, and sell at the close. Source: Nagel 2012, "Evaporating Liquidity", Review of Financial Studies. Caveat: only 66 trades in 24 years, it was profitable in just 13 of 24 years, and one day (9 April 2025) produced 28% of its total profit. Without its 10 best days its Sharpe is close to zero. Read it as an illustration of the panic-rebound effect, not as a strategy.

027 and 068 are the same underlying bet (buy after a panic) and share their best days. So this showcase holds two independent ideas, not three.

![All rules before and after 2015](results/is_vs_oos.png)

## Results by family (daily rules)

| Family | Variants | Positive out-of-sample | Median out-of-sample Sharpe | Median gross edge per trade | Median net edge per trade |
|---|---|---|---|---|---|
| Ensembles | 50 | 31 | 0.07 | 4.1 bp | 2.6 bp |
| Calendar | 100 | 55 | 0.06 | 2.9 bp | 1.0 bp |
| Mean reversion | 90 | 54 | 0.05 | 5.4 bp | 3.7 bp |
| Volatility regime | 100 | 52 | 0.02 | 1.3 bp | -0.2 bp |
| Gap continuation | 90 | 19 | -0.21 | -1.0 bp | -2.5 bp |
| Gap fade | 120 | 34 | -0.23 | -1.1 bp | -3.0 bp |
| Cross-asset lead-lag | 80 | 22 | -0.39 | -0.7 bp | -2.2 bp |
| Overnight / intraday | 100 | 19 | -0.43 | 0.2 bp | -2.5 bp |

Hourly rules (opening-range breakouts, intraday momentum, VWAP and others) only have two years of free hourly data, which is far too short to judge 220 variants. Opening-range breakouts were the only hourly family near break-even (median out-of-sample Sharpe 0.03); intraday momentum lost money after costs in 75 of 90 variants. These rules are kept on a separate provisional board until they can be re-run on minute data from 2016.

Every base rule with its status: [results/RESULTS.md](results/RESULTS.md). All 1000 rows with every metric: [results/results.csv](results/results.csv).

## Method

- **What counts as a day trade.** Every position is opened and closed on the same day. Daily rules buy or sell at the open and exit at the close. Hourly rules enter at the close of an hourly bar and are forced flat at 16:00.
- **No peeking.** A daily rule only ever receives today's opening price and yesterday's bars. Today's high, low and close do not exist in the data it sees. On top of that, every one of the 1000 variants is re-run on history cut off at a past date, and its signals before the cut must not change. All pass.
- **Costs.** Charged on both sides of every trade, by ticker and order type: 1 bp at the open and 0.5 bp at the close for SPY, QQQ, IWM and DIA; 2 bp and 1 bp for sector and other ETFs; 3 bp and 2 bp for the least liquid. Every result is also re-run at double costs.
- **Short-sale rule.** Shorts are skipped the day after a 10% drop, as SEC Rule 201 requires.
- **In-sample and out-of-sample.** 2003-2014 and 2015-2026. Before 2003 is warm-up only.
- **Gates, written before the first backtest.** A base rule must have at least 7 of its 10 settings profitable out-of-sample, its median setting must survive double costs, and its best in-sample setting needs a Deflated Sharpe Ratio of 0.95 or more with the trial count set to 1000. The Deflated Sharpe Ratio (Bailey and López de Prado, 2014) asks how good the best of 1000 random rules would look by luck. With this many trials, the best of 1000 rules with no skill at all would be expected to show an out-of-sample Sharpe of about 1.5 by luck. The best rule here reached 0.9.
- **Controls.** 11 rules are included because they should fail, including a seeded coin flip (031) and an exact mirror pair (009 and 018, where one is the other with the sign flipped). They show what noise looks like on this test bench.

What is not modelled: whether Yahoo's opening price is the price a real market-on-open order would get, borrow costs on shorts, taxes, and pattern-day-trader account rules.

## Run it yourself

```
pip install -r requirements.txt
python tests/test_engine.py     # hand-checked engine tests
python run.py                   # all rules, writes results/ (slow: the ensembles call hundreds of rules)
python run.py --ids 27-27       # one base rule, printed only
```

The first run downloads daily prices back to 1993 and the most recent 730 days of hourly bars. Yahoo only serves the last 730 days of hourly data, so your hourly sample will not match this one exactly.

## Add a rule

Create `rules/b101_your_rule.py` with `NAME`, `FAMILY`, `DATA` (`"daily"` or `"hourly"`), `SOURCE`, a `GRID` of parameter settings and a `signal(view, **params)` function that returns a DataFrame of weights (+ long, - short, 0 flat). Copy the shape of [b001](rules/b001_gap_fade_pct.py) and use the helpers in [rules/lib.py](rules/lib.py). The lookahead test runs on it automatically.

## Layout

```
engine.py      data, the leak-proof views, daily and hourly backtests, statistics
rank.py        the gates and the Deflated Sharpe Ratio
run.py         runs every rule and setting, writes results/
report.py      charts and tables
rules/         100 base rule files and shared helpers (lib.py)
tests/         engine tests with hand-worked numbers
SPEC.md        every rule, its 10 settings and its source, fixed before testing
results/       results.csv, RESULTS.md and the charts
```

Sister projects: [Strategy Finale](https://github.com/Essa-Shakeel/strategy-finale) (one rule picked from all of them and tested on 2024-2026), [Swing 10000](https://github.com/Essa-Shakeel/swing-10000), [Quant 100](https://github.com/Essa-Shakeel/quant-100), 100 longer-horizon strategies on the same ETFs.

## Disclaimer

This is research and education, not investment advice. Backtests are simulations: they are not live trading results and they do not predict future returns. Day trading carries extra risks that a backtest does not show, including fills, outages and the speed of your own decisions.

## License

MIT
