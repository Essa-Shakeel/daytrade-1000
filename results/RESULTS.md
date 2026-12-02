# Results

Every base rule (10 variants each), sorted by median out-of-sample Sharpe (2015-2026, net of costs). The representative variant is the one with the best in-sample Sharpe; out-of-sample results are never used to choose. DSR is the Deflated Sharpe Ratio with N = 1000 trials. All 1000 variants with every metric are in [results.csv](results.csv).

| Base | Rule | Family | Data | Variants with OOS Sharpe > 0 | Median OOS Sharpe | Median OOS Sharpe, 2x costs | Representative | Its DSR | Its P&L from best 10 days | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| 027 | Intraday reversal (1 day) | overnight/intraday | daily | 10/10 | 0.43 | 0.29 | DT-027-08 | 0.00 | 38.7% | not significant after 1000 trials |
| 035 | ORB with close stop (SPY) | opening range breakout | hourly | 10/10 | 0.43 | 0.02 | DT-035-04 | 0.00 | 163.4% | provisional (short hourly sample) |
| 085 | Period-end rebalance (SPY vs TLT) | calendar | daily | 9/10 | 0.43 | 0.19 | DT-085-01 | 0.02 | 41.2% | not significant after 1000 trials |
| 082 | Turnaround Tuesday | calendar | daily | 10/10 | 0.38 | 0.34 | DT-082-05 | 0.00 | 70.9% | not significant after 1000 trials |
| 068 | VIX spike gap fade (SPY) | volatility regime | daily | 10/10 | 0.32 | 0.29 | DT-068-08 | 0.00 | 98.4% | not significant after 1000 trials |
| 065 | VIX high long (SPY) | volatility regime | daily | 10/10 | 0.31 | 0.26 | DT-065-08 | 0.00 | 96.4% | not significant after 1000 trials |
| 037 | ORB after setup day (SPY, QQQ) | opening range breakout | hourly | 7/10 | 0.31 | -0.04 | DT-037-10 | 0.00 | 510.0% | provisional (short hourly sample) |
| 032 | ORB 1-bar range, close break (SPY, QQQ) | opening range breakout | hourly | 10/10 | 0.29 | -0.18 | DT-032-10 | 0.00 | 386.6% | provisional (short hourly sample) |
| 044 | IBS with no overnight rebound | mean reversion intraday | daily | 9/10 | 0.28 | 0.23 | DT-044-08 | 0.00 | 68.3% | not significant after 1000 trials |
| 042 | RSI(2) open to close | mean reversion intraday | daily | 9/10 | 0.20 | 0.14 | DT-042-10 | 0.00 | 94.4% | not significant after 1000 trials |
| 045 | Close streak reversal (SPY) | mean reversion intraday | daily | 8/10 | 0.19 | 0.16 | DT-045-10 | 0.00 | 150.4% | not significant after 1000 trials |
| 098 | Mean reversion ensemble (SPY) | ensembles | daily | 9/10 | 0.16 | 0.10 | DT-098-04 | 0.00 | 73.5% | not significant after 1000 trials |
| 008 | Gap fade exhaustion (SPY) | gap fade | daily | 9/10 | 0.16 | 0.15 | DT-008-06 | 0.00 | 71.2% | not significant after 1000 trials |
| 049 | Eighty-twenty (SPY) | mean reversion intraday | daily | 9/10 | 0.13 | 0.03 | DT-049-07 | 0.00 | 58.4% | not significant after 1000 trials |
| 100 | Family vote (SPY) | ensembles | daily | 10/10 | 0.11 | 0.07 | DT-100-08 | 0.00 | 103.4% | not significant after 1000 trials |
| 067 | VIX stretch long (SPY) | volatility regime | daily | 8/10 | 0.11 | 0.07 | DT-067-03 | 0.00 | 216.0% | not significant after 1000 trials |
| 043 | IBS open to close | mean reversion intraday | daily | 6/10 | 0.11 | -0.02 | DT-043-02 | 0.00 | 58.1% | fails base gates |
| 077 | Holiday effect | calendar | daily | 7/10 | 0.09 | 0.01 | DT-077-09 | 0.00 | 136.6% | not significant after 1000 trials |
| 076 | Turn of the month | calendar | daily | 6/10 | 0.07 | -0.01 | DT-076-09 | 0.00 | 58.3% | fails base gates |
| 091 | Relative gap convergence (pairs at the open) | cross-asset lead-lag | daily | 6/10 | 0.07 | -0.28 | DT-091-04 | 0.00 | 53.1% | fails base gates |
| 061 | Session extreme follow (control) | momentum intraday (control) | hourly | 5/10 | 0.06 | -0.33 | DT-061-05 | 0.00 | 206.3% | provisional (short hourly sample) |
| 017 | Gap after narrow range (SPY) | gap continuation | daily | 6/10 | 0.05 | -0.04 | DT-017-05 | 0.00 | 184.6% | fails base gates |
| 013 | Gap and go (SPY) | gap continuation | daily | 5/10 | 0.04 | -0.02 | DT-013-05 | 0.00 | 108.4% | fails base gates |
| 071 | Implied over realised volatility long (SPY) | volatility regime | daily | 6/10 | 0.02 | -0.23 | DT-071-10 | 0.00 | 103.9% | fails base gates |
| 007 | Gap fade after streak (SPY) | gap fade | daily | 7/10 | 0.02 | -0.02 | DT-007-07 | 0.00 | 127.3% | fails base gates |
| 099 | Regime or calendar ensemble (SPY) | ensembles | daily | 6/10 | 0.01 | -0.06 | DT-099-04 | 0.00 | 109.5% | fails base gates |
| 047 | Open beyond prior extreme (SPY) | mean reversion intraday | daily | 5/10 | 0.01 | -0.05 | DT-047-09 | 0.00 | 305.4% | fails base gates |
| 034 | ORB 2-hour range (ETFs) | opening range breakout | hourly | 5/10 | 0.00 | -0.47 | DT-034-04 | 0.00 | 199.1% | provisional (short hourly sample) |
| 080 | Macro announcement days (SPY, TLT) | calendar | daily | 5/10 | -0.00 | -0.07 | DT-080-09 | 0.00 | 118.1% | fails base gates |
| 070 | Gap and go by VIX regime (SPY) | volatility regime | daily | 5/10 | -0.00 | -0.10 | DT-070-10 | 0.00 | 105.5% | fails base gates |
| 073 | Range expansion day after (SPY) | volatility regime | daily | 5/10 | -0.01 | -0.04 | DT-073-02 | 0.00 | 39.9% | fails base gates |
| 064 | Gap and first hour agree | momentum intraday | hourly | 5/10 | -0.03 | -0.17 | DT-064-09 | 0.00 | 920.5% | provisional (short hourly sample) |
| 046 | Bollinger at open (SPY) | mean reversion intraday | daily | 4/10 | -0.04 | -0.18 | DT-046-05 | 0.00 | 1168.4% | fails base gates |
| 003 | Gap fade z-score (SPY) | gap fade | daily | 5/10 | -0.04 | -0.11 | DT-003-09 | 0.00 | 143.2% | fails base gates |
| 048 | Big down day bounce | mean reversion intraday | daily | 4/10 | -0.04 | -0.06 | DT-048-03 | 0.00 | 151.2% | fails base gates |
| 001 | Gap fade (SPY) | gap fade | daily | 5/10 | -0.04 | -0.15 | DT-001-02 | 0.00 |  | fails base gates |
| 092 | Risk-off open (SPY) | cross-asset lead-lag | daily | 5/10 | -0.05 | -0.09 | DT-092-10 | 0.00 | 250.8% | fails base gates |
| 021 | Large-gap continuation (TLT, GLD) | gap continuation | daily | 5/10 | -0.05 | -0.36 | DT-021-08 | 0.00 | 55.9% | fails base gates |
| 083 | Monday weekend gap (SPY) | calendar | daily | 5/10 | -0.05 | -0.12 | DT-083-10 | 0.00 | 151.3% | fails base gates |
| 002 | Gap fade ATR (SPY) | gap fade | daily | 4/10 | -0.06 | -0.17 | DT-002-09 | 0.00 | 160.5% | fails base gates |
| 093 | VIX and price divergence | cross-asset lead-lag | daily | 5/10 | -0.06 | -0.11 | DT-093-06 | 0.00 | 226.5% | fails base gates |
| 066 | VIX low long (SPY) | volatility regime | daily | 3/10 | -0.06 | -0.39 | DT-066-08 | 0.00 |  | fails base gates |
| 081 | Month of year | calendar (control) | daily | 4/10 | -0.07 | -0.21 | DT-081-03 | 0.00 | 209.4% | fails base gates |
| 033 | First-hour direction (SPY, QQQ) | opening range breakout | hourly | 4/10 | -0.08 | -0.38 | DT-033-02 | 0.00 | 133.6% | provisional (short hourly sample) |
| 004 | Gap-down fade in uptrend (SPY) | gap fade | daily | 3/10 | -0.08 | -0.20 | DT-004-01 | 0.00 |  | fails base gates |
| 072 | Volatility-scaled always long (SPY) | volatility regime (control) | daily | 0/10 | -0.08 | -0.41 | DT-072-07 | 0.00 |  | fails base gates |
| 074 | Vol regime gap switch | volatility regime | daily | 3/10 | -0.09 | -0.22 | DT-074-09 | 0.00 |  | fails base gates |
| 075 | Day of week long | calendar (control) | daily | 3/10 | -0.11 | -0.23 | DT-075-04 | 0.00 | 235.7% | fails base gates |
| 058 | Rest of day momentum | momentum intraday | hourly | 4/10 | -0.12 | -0.61 | DT-058-01 | 0.00 | 926.9% | provisional (short hourly sample) |
| 069 | Gap fade by VIX regime (SPY) | volatility regime | daily | 2/10 | -0.13 | -0.19 | DT-069-08 | 0.00 |  | fails base gates |
| 031 | Random direction (control) | overnight/intraday (control) | daily | 3/10 | -0.14 | -0.42 | DT-031-06 | 0.00 | 136.4% | fails base gates |
| 019 | Volume-confirmed gap (SPY) | gap continuation | daily | 1/10 | -0.14 | -0.18 | DT-019-01 | 0.00 | 209.5% | fails base gates |
| 097 | Gap fade vs go ensemble (SPY) | ensembles | daily | 4/10 | -0.15 | -0.24 | DT-097-07 | 0.00 |  | fails base gates |
| 078 | FOMC day (SPY, TLT) | calendar | daily | 4/10 | -0.17 | -0.28 | DT-078-09 | 0.00 | 148.1% | fails base gates |
| 096 | Gap fade ensemble (SPY) | ensembles | daily | 2/10 | -0.20 | -0.35 | DT-096-10 | 0.00 | 559.1% | fails base gates |
| 022 | Intraday always long | overnight/intraday (control) | daily | 3/10 | -0.21 | -0.69 | DT-022-04 | 0.00 |  | fails base gates |
| 016 | Trend-aligned gap (SPY) | gap continuation | daily | 0/10 | -0.25 | -0.38 | DT-016-09 | 0.00 |  | fails base gates |
| 020 | Large-gap continuation (basket) | gap continuation | daily | 2/10 | -0.27 | -0.36 | DT-020-02 | 0.00 | 265.7% | fails base gates |
| 010 | Gap fade multi-equity | gap fade | daily | 0/10 | -0.27 | -0.47 | DT-010-01 | 0.00 |  | fails base gates |
| 086 | Bonds lead stocks (TLT to SPY) | cross-asset lead-lag | daily | 3/10 | -0.27 | -0.56 | DT-086-06 | 0.00 |  | fails base gates |
| 051 | First-hour fade (SPY, QQQ) | mean reversion intraday | hourly | 3/10 | -0.29 | -0.36 | DT-051-08 | 0.00 | 215.8% | provisional (short hourly sample) |
| 014 | Breakaway gap (SPY, QQQ) | gap continuation | daily | 0/10 | -0.30 | -0.41 | DT-014-08 | 0.00 |  | fails base gates |
| 087 | Credit leads equity (HYG-LQD) | cross-asset lead-lag | daily | 3/10 | -0.30 | -0.51 | DT-087-10 | 0.00 |  | fails base gates |
| 090 | Sector leads market (sector vs SPY) | cross-asset lead-lag | daily | 0/10 | -0.30 | -0.58 | DT-090-10 | 0.00 | 91.5% | fails base gates |
| 030 | Overnight streak fade | overnight/intraday | daily | 2/10 | -0.31 | -0.38 | DT-030-10 | 0.00 | 384.4% | fails base gates |
| 012 | Gap fade every day (control) | gap fade (control) | daily | 1/10 | -0.33 | -0.80 | DT-012-09 | 0.00 |  | fails base gates |
| 006 | Gap fade partial | gap fade | daily | 0/10 | -0.35 | -0.44 | DT-006-04 | 0.00 |  | fails base gates |
| 015 | Open beyond n-day range (SPY) | gap continuation | daily | 0/10 | -0.37 | -0.50 | DT-015-07 | 0.00 |  | fails base gates |
| 025 | Overnight reversal | overnight/intraday | daily | 0/10 | -0.39 | -0.64 | DT-025-08 | 0.00 |  | fails base gates |
| 094 | Bond first hour leads SPY | cross-asset lead-lag | hourly | 3/10 | -0.40 | -0.81 | DT-094-01 | 0.00 |  | provisional (short hourly sample) |
| 024 | Intraday persistence | overnight/intraday | daily | 0/10 | -0.46 | -0.71 | DT-024-09 | 0.00 |  | fails base gates |
| 005 | Gap-up fade in downtrend (SPY) | gap fade | daily | 0/10 | -0.46 | -0.51 | DT-005-05 | 0.00 |  | fails base gates |
| 053 | Afternoon fade (SPY, IWM) | mean reversion intraday | hourly | 2/10 | -0.50 | -0.68 | DT-053-02 | 0.00 |  | provisional (short hourly sample) |
| 079 | Options expiration week (SPY, QQQ) | calendar | daily | 2/10 | -0.51 | -0.59 | DT-079-05 | 0.00 | 194.9% | fails base gates |
| 036 | ORB after narrow first hour (SPY) | opening range breakout | hourly | 1/10 | -0.55 | -0.90 | DT-036-07 | 0.00 |  | provisional (short hourly sample) |
| 023 | Intraday always short | overnight/intraday (control) | daily | 1/10 | -0.61 | -1.08 | DT-023-06 | 0.00 |  | fails base gates |
| 052 | VWAP reversion (SPY) | mean reversion intraday | hourly | 0/10 | -0.73 | -1.00 | DT-052-07 | 0.00 | 263.3% | provisional (short hourly sample) |
| 029 | Fixed intraday pairs (control) | overnight/intraday (control) | daily | 0/10 | -0.79 | -1.75 | DT-029-06 | 0.00 |  | fails base gates |
| 088 | US leads international (SPY to EFA/EEM) | cross-asset lead-lag | daily | 0/10 | -0.80 | -1.15 | DT-088-09 | 0.00 |  | fails base gates |
| 028 | Night and day beta (sectors) | overnight/intraday | daily | 0/10 | -0.86 | -1.87 | DT-028-03 | 0.00 |  | fails base gates |
| 038 | ORB multi-ETF basket | opening range breakout | hourly | 0/10 | -0.87 | -1.67 | DT-038-06 | 0.00 |  | provisional (short hourly sample) |
| 011 | Gap fade bonds | gap fade | daily | 0/10 | -0.91 | -1.50 | DT-011-10 | 0.00 |  | fails base gates |
| 050 | Sector reversal intraday, cross-sectional | mean reversion intraday | daily | 0/10 | -0.93 | -2.04 | DT-050-01 | 0.00 | 14.0% | fails base gates |
| 089 | Large leads small (SPY to IWM) | cross-asset lead-lag | daily | 0/10 | -0.93 | -1.41 | DT-089-07 | 0.00 |  | fails base gates |
| 009 | Gap fade sectors cross-section | gap fade | daily | 0/10 | -0.97 | -2.24 | DT-009-02 | 0.00 | 9.2% | fails base gates |
| 062 | Same bar periodicity (SPY) | momentum intraday | hourly | 0/10 | -0.99 | -2.43 | DT-062-01 | 0.00 |  | provisional (short hourly sample) |
| 026 | Tug of war sectors (cross-sectional) | overnight/intraday | daily | 0/10 | -1.06 | -2.37 | DT-026-02 | 0.00 | 53.2% | fails base gates |
| 055 | First and penultimate half hour agree | momentum intraday | hourly | 0/10 | -1.21 | -2.53 | DT-055-07 | 0.00 |  | provisional (short hourly sample) |
| 095 | Sector first hour, cross-sectional | cross-asset lead-lag | hourly | 0/10 | -1.25 | -2.64 | DT-095-02 | 0.00 |  | provisional (short hourly sample) |
| 057 | Last half hour high volatility | momentum intraday | hourly | 1/10 | -1.43 | -2.00 | DT-057-10 | 0.00 | 150.1% | provisional (short hourly sample) |
| 018 | Sector gap continuation (cross-section) | gap continuation (control) | daily | 0/10 | -1.44 | -2.70 | DT-018-01 | 0.00 |  | fails base gates |
| 084 | Time-of-day long (SPY) | calendar (control) | hourly | 0/10 | -1.54 | -2.88 | DT-084-09 | 0.00 |  | provisional (short hourly sample) |
| 054 | First hour predicts last hour | momentum intraday | hourly | 0/10 | -1.60 | -2.74 | DT-054-01 | 0.00 |  | provisional (short hourly sample) |
| 059 | Rest of day predicts last half hour | momentum intraday | hourly | 0/10 | -1.90 | -2.90 | DT-059-02 | 0.00 |  | provisional (short hourly sample) |
| 063 | Sectors into close, cross-sectional | momentum intraday | hourly | 0/10 | -6.07 | -11.55 | DT-063-02 | 0.00 |  | provisional (short hourly sample) |
