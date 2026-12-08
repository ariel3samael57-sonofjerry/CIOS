# Hull moving average for paper evolve (jobs #4666 / #4972)

Paper only. Read-only on cached OHLC; no live path touched.

`krakenbot/evolve/hull_ma.py`: `wma`, `hma` (`WMA(2*WMA(x, n/2) - WMA(x, n), round(sqrt(n)))`) and
`hma_trade_returns`, a long-only crossover with the same entry/exit/fee rules as
`wf_stability.sma_trade_returns`. Replaces the earlier done jobs #4504/#4578, which left only a
13-line and an 8-line untested C snippet in `indicators/hull_ma.c` and `paper/indicators/hull_ma.c`
(not wired to anything). Tests: `tests/krakenbot-hull-ma.sh` (10 tests, includes "HMA lags less than
SMA on a ramp").

Run: `python3 -m krakenbot.evolve.hull_ma ~/cios/data/ohlc/*_15.csv --fast 10 --slow 30`

## Result (2026-12-08): SMA vs HMA crossover, 93 Kraken 15m files, 0.26 % fee per side

| pair | rule | trades | mean net / trade | win rate |
|---|---|---|---|---|
| 10/30 | SMA | 2,971 | -0.35 % | 21.9 % |
| 10/30 | HMA | 7,787 | -0.48 % | 23.1 % |
| 5/50 | SMA | 2,682 | -0.40 % | 18.7 % |
| 5/50 | HMA | 8,334 | -0.45 % | 18.3 % |

## Reading it

- The HMA reacts faster, so it trades about 2.6 to 3.1 times as often. The win rate barely moves
  and the mean net return per trade is slightly worse, because each extra trade pays 0.52 % in fees.
- Neither rule makes money on this window (about 17 days, one regime). The Hull average is a
  lower-lag signal, not an edge; the useful use is as a faster trend input to filters, not as a
  stand-alone crossover.
- Caveats: pooled across 93 pairs of very different liquidity; no slippage; fixed 0.26 % fee.
