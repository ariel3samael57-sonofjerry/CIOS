# Forex Fibonacci signals (job #3958, verified in #3959) - paper study

Paper only. Read-only replay of cached OANDA H4 candles
(`/root/cios/forexbot/state/candles-long.json`, 7 majors, 4999 bars each,
2023-09-20 to 2026-12-08 06:00 UTC). The live forexbot was not touched.

Code: `forexbot/fib_signals.py` (swings, retracements, extensions, Fibonacci
pivots, candle confirmation, round numbers, confluence score, signals) and
`forexbot/fib_eval.py` (honest replay). Tests: `tests/forex-fib-signals.sh`
(unit) and `tests/forex-fib-verification.sh` (look-ahead, determinism, accounting).

## Verification fixes (#3959)

The verification tests found two defects in the first version; both are fixed
and the numbers below are re-run after the fixes.

1. **Look-ahead in swing merging.** Same-kind consecutive swings were merged
   over the whole series, so at bar i the signal generator could not see a swing
   that a later, more extreme swing would replace. Swings are now merged
   incrementally as each one becomes known (`find_swings(merge=False)` + streaming
   merge). `test_no_lookahead_truncation_invariance` fails on the old code.
2. **Entry beyond the target.** A bar that closed above the leg end (long) was
   accepted as a pullback entry, giving a target below the entry. Entries must now
   close inside the leg (between the 61.8 % level and the leg end).

## Rules

- Swings: fractal highs/lows (3 bars each side), used only once confirmed;
  consecutive same-kind swings merged as they become known.
- Leg = last two confirmed swings, at least 30 pips.
- Entry: bar pulls back to at least the 38.2 % level and closes between the
  61.8 % level and the leg end; leg voided once price reaches the 78.6 % level.
- Confluence score (0-4): level touch, trend structure (the leg broke the previous
  swing of the same kind), pin bar or engulfing confirmation, round number
  (50-pip grid, 5-pip tolerance). Signal needs score >= 3.
- Stop: 78.6 % level -/+ 2 pips. Target: 127.2 % extension. 60-bar time exit.
- Costs: 1.5-pip spread on every trade. Stop and target in the same bar count
  as the stop. One open trade per pair.
- Chance baseline: 200 random-entry runs, same sides and stop/target
  distances, seed 3958.

## Result (re-run 2026-12-08 after the fixes)

| | trades | win rate | expectancy (R) | total R |
|---|---|---|---|---|
| all | 802 | 40.4% | -0.035 | -28.4 |
| first half | 397 | 40.3% | -0.031 | -12.2 |
| second half | 405 | 40.5% | -0.040 | -16.2 |

Random baseline mean expectancy -0.040 R; p-value
0.43 (share of random runs doing at least as well).
Exits: 471 stop, 316 target, 15 time.

| pair | trades | win rate | expectancy (R) |
|---|---|---|---|
| AUD_USD | 116 | 39.7% | -0.042 |
| EUR_USD | 116 | 42.2% | -0.007 |
| GBP_USD | 126 | 33.3% | -0.247 |
| NZD_USD | 115 | 43.5% | +0.042 |
| USD_CAD | 110 | 50.9% | +0.147 |
| USD_CHF | 109 | 31.2% | -0.253 |
| USD_JPY | 110 | 42.7% | +0.136 |

| score | trades | win rate | expectancy (R) |
|---|---|---|---|
| 3 | 732 | 40.7% | -0.020 |
| 4 | 70 | 37.1% | -0.194 |

## Verdict

No edge. After spread the family loses (-0.035 R per trade),
it is not distinguishable from random entries with the same risk
(p = 0.43), both halves are negative, and the highest-confluence
trades (score 4) are the worst. Three pairs are positive
(USD_CAD, USD_JPY, NZD_USD) and four negative (GBP_USD and USD_CHF clearly);
with seven pairs that spread is what noise looks like, and USD_JPY (+0.136 R on 110 trades)
would need its own out-of-sample test before being read as a result.
Do not wire these signals into the paper forexbot as-is.

Reproduce: `python3 forexbot/fib_eval.py /root/cios/forexbot/state/candles-long.json`
