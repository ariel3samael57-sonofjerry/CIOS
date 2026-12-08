# Position sizing under fat-tail returns, Monte Carlo stress (job #4753)

Paper only. `krakenbot/evolve/fat_tail_sizing.py` pools 152,003 real 15m bar returns
from the Kraken OHLC cache (bars moving more than 50 % dropped as bad ticks) and
bootstraps 1,000 paths of 96 bars (24 h) for several size fractions (equity risked per
bar return). Three pools are compared: empirical, a gaussian control with the same mean
and sd, and the empirical pool with returns below its 1st percentile doubled.
Read-only on `~/cios/data/ohlc/*_15.csv`. Tests: `tests/krakenbot-fat-tail-sizing.sh` (8 tests).

Run: `python3 -m krakenbot.evolve.fat_tail_sizing ~/cios/data/ohlc/*_15.csv --paths 1000`

Pool moments: sd 1.11 % per bar, excess kurtosis 164, 1st / 99th percentile
-2.64 % / +2.91 %, worst bar -45.2 %.

## Result (2026-12-08): p5 final equity / P(max drawdown >= 30 %) / P(final < 0.5)

| size fraction | empirical | gaussian control | empirical, tail x2 |
|---|---|---|---|
| 0.5 | 0.921 / 0.1 % / 0 % | 0.914 / 0 % / 0 % | 0.852 / 0.4 % / 0.1 % |
| 1.0 | 0.845 / 0.7 % / 0.1 % | 0.832 / 0 % / 0 % | 0.718 / 6.8 % / 0.5 % |
| 2.0 | 0.704 / 11.2 % / 0.5 % | 0.683 / 16.6 % / 0 % | 0.457 / 32.3 % / 6.5 % |

## Reading it

- The real tails show up at moderate sizes: at full size (1.0) a 30 % drawdown happens
  in 0.7 % of day-long paths against 0 % for the gaussian control, and ruin
  (equity < 0.5) is 0.1 % against 0 %.
- At 2x the gaussian control is actually *worse* on drawdown (16.6 % vs 11.2 %). With
  kurtosis 164 the pool's sd is inflated by rare giant bars, so a gaussian with the
  same sd is noisier on typical days. Matching the sd does not match the risk, so
  the control is not "the safe case"; the stress column is the useful one.
- If the left tail is twice as bad as history, full size already has a 6.8 % chance of
  a 30 % drawdown in a day and 2x size has a 6.5 % chance of losing half the account.
- Caveats: iid bootstrap (ignores the volatility clustering shown in #4659, so real
  drawdowns would be clumpier), 17 days of data, pooled across 93 files of very
  different liquidity, no fees or slippage. A size fraction of 1.0 or less is the
  only range supported by spot paper trading; 2.0 is shown for completeness.
