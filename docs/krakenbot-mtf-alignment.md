# Multi-timeframe alignment filter, paper evolve (jobs #3590 / #3653)

Paper only. `krakenbot/evolve/mtf_alignment.py` scores each 15m bar by the agreement of
trend states on 15m, 1h (x4) and 4h (x16): +1 when close is above a rising EMA(20),
-1 when below a falling one, else 0; the score is their mean. Higher bars are used only
after they have completed (a truncation-invariance test enforces no look-ahead).
Read-only on `~/cios/data/ohlc/*_15.csv`.

Run: `python3 -m krakenbot.evolve.mtf_alignment ~/cios/data/ohlc/*_15.csv --horizon 16`
Tests: `tests/krakenbot-mtf-alignment.sh` (10 tests).

## Result (2026-12-08, 92 pairs, forward return over 16 bars = 4 h, gross of fees)

| bars | count | mean forward return | share up |
|---|---|---|---|
| all | 120,973 | -0.007 % | 45.6 % |
| long-aligned (score = +1) | 22,731 | +0.233 % | 42.9 % |
| short-aligned (score = -1) | 41,369 | -0.207 % | 45.7 % |
| not aligned | 56,873 | +0.043 % | 46.5 % |

## Reading it

Alignment carries a directional signal: bars where all three timeframes are up were
followed by +0.23 % on average versus about 0 for all bars, and fully-down bars by
-0.21 %. The share of up moves is *lower* when aligned long, so the mean is carried by
a few larger winners, not a high hit rate. The edge is smaller than the 0.52 %
round-trip fee, so as a standalone entry rule it would still lose; the use is as a
filter that removes counter-trend entries. Caveats: about 17 days of one market
regime, strongly correlated pairs, overlapping 16-bar windows (the counts overstate
independent samples), no significance test. Re-run on longer history before gating
any paper strategy.
