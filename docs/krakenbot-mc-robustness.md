# Monte Carlo robustness tester for paper evolve candidates (jobs #3522 / #3645)

Paper only. `krakenbot/evolve/mc_robustness.py` resamples a candidate's closed-trade
returns (bootstrap with replacement, optional blocks, or shuffle) into compounded
paths and reports P(profit), final-return percentiles, drawdown percentiles and the
probability of a >= 50 % drawdown. A candidate is *robust* only if P(profit) >= 80 %,
the 5th-percentile final return is positive, and P(ruin) <= 5 %. Deterministic per seed.
`sweep` treats one (OHLC file x SMA parameter pair) as one candidate, so every path is a
single-market trade sequence. Tests: `tests/krakenbot-mc-robustness.sh` (9 tests).

Run: `python3 -m krakenbot.evolve.mc_robustness ~/cios/data/ohlc/*_15.csv --paths 500`

## Result (2026-12-08, 500 paths, 0.26 % fee per side, SMA crossovers on Kraken 15m)

| SMA pair | candidates | robust | median P(profit) | median final (p50) | median max-DD (p95) |
|---|---|---|---|---|---|
| 5/30 | 76 | 0 | 1.3 % | -26.3 % | 42.7 % |
| 5/50 | 65 | 0 | 2.6 % | -23.3 % | 38.8 % |
| 5/100 | 36 | 0 | 1.1 % | -24.9 % | 36.4 % |
| 10/30 | 66 | 0 | 2.0 % | -23.5 % | 41.8 % |
| 10/50 | 49 | 0 | 2.2 % | -22.4 % | 38.0 % |
| 10/100 | 21 | 0 | 1.4 % | -23.7 % | 35.1 % |
| 20/30 | 68 | 0 | 1.1 % | -23.7 % | 43.0 % |
| 20/50 | 39 | 0 | 2.2 % | -22.2 % | 40.4 % |
| 20/100 | 7 | 0 | 1.0 % | -21.8 % | 32.8 % |

## Reading it

None of the 427 candidates is robust: after fees a plain SMA crossover loses in
nearly every resampled path, which is what the gate should say about a rule with no
edge. This shows the tester rejects a no-edge family; it has not yet been shown to
accept a genuinely good one on real data (the unit tests do that on synthetic
winners). The window is about 17 days, so trade counts per candidate are small.
