# Forex Fibonacci signals (job #3958) - paper study

Paper only. Read-only replay of cached OANDA H4 candles
(`/root/cios/forexbot/state/candles-long.json`, 7 majors, 4999 bars each,
2023-09-20 to 2026-12-08 06:00 UTC). The live forexbot was not touched.

Code: `forexbot/fib_signals.py` (swings, retracements, extensions, Fibonacci
pivots, candle confirmation, round numbers, confluence score, signals) and
`forexbot/fib_eval.py` (honest replay). Tests: `tests/forex-fib-signals.sh`.

## Rules

- Swings: fractal highs/lows (3 bars each side), only used once confirmed
  (no look-ahead); consecutive same-kind swings merged.
- Leg = last two confirmed swings, at least 30 pips.
- Entry: bar pulls back to at least the 38.2 % level and closes no deeper
  than the 61.8 % level; leg voided once price reaches the 78.6 % level.
- Confluence score (0-4): level touch, trend structure (the leg broke the previous
  swing of the same kind), pin bar or
  engulfing confirmation, round number (50-pip grid, 5-pip tolerance).
  Signal needs score >= 3.
- Stop: 78.6 % level -/+ 2 pips. Target: 127.2 % extension. 60-bar time exit.
- Costs: 1.5-pip spread on every trade. Stop and target in the same bar count
  as the stop. One open trade per pair.
- Chance baseline: 200 random-entry runs, same sides and stop/target
  distances, seed 3958.

## Result (run 2026-12-08)

| | trades | win rate | expectancy (R) | total R |
|---|---|---|---|---|
| all | 786 | 40.7% | -0.014 | -11.0 |
| first half | 391 | 41.4% | -0.003 | -1.2 |
| second half | 395 | 40.0% | -0.025 | -9.8 |

Random baseline mean expectancy -0.037 R; p-value
0.31 (share of random runs doing at least as well).
Exits: 451 stop, 317 target, 18 time.

| pair | trades | win rate | expectancy (R) |
|---|---|---|---|
| AUD_USD | 112 | 39.3% | -0.038 |
| EUR_USD | 121 | 41.3% | +0.010 |
| GBP_USD | 119 | 34.5% | -0.184 |
| NZD_USD | 117 | 43.6% | +0.043 |
| USD_CAD | 105 | 47.6% | +0.074 |
| USD_CHF | 103 | 32.0% | -0.241 |
| USD_JPY | 109 | 46.8% | +0.239 |

| score | trades | win rate | expectancy (R) |
|---|---|---|---|
| 3 | 721 | 41.2% | +0.004 |
| 4 | 65 | 35.4% | -0.212 |

## Verdict

No edge. After spread the family loses slightly (-0.014 R per
trade), it is not distinguishable from random entries with the same risk
(p = 0.31), the second half is worse than the first, and the
highest-confluence trades (score 4) are the worst. The USD_JPY number
(+0.239 R on 109 trades) is one pair out of seven
and should not be read as a result without its own out-of-sample test.
Do not wire these signals into the paper forexbot as-is.

Reproduce: `python3 forexbot/fib_eval.py /root/cios/forexbot/state/candles-long.json`
