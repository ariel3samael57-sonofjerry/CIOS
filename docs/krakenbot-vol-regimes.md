# Volatility regime clustering, paper krakenbot (job #4659)

Paper only. `krakenbot/vol_regimes.py` cuts each cached Kraken 15m OHLC series into
non-overlapping 4-hour blocks (16 bars), takes each block's volatility (std of log
returns) divided by that pair's median block volatility so pairs can be pooled, and
groups them with a deterministic 1-D k-means (k = 3). Read-only on
`~/cios/data/ohlc/*_15.csv`. The job title says 2026-Q2; the cache only holds about
17 days (late Nov to 8 Dec 2026), so this is the available window, not Q2.

Run: `python3 -m krakenbot.vol_regimes ~/cios/data/ohlc/*_15.csv --k 3`
Tests: `tests/krakenbot-vol-regimes.sh` (8 tests).

## Result (2026-12-08, 92 pairs, 9,385 blocks)

| regime | centre (x median vol) | share of blocks | P(stay in regime) | iid expectation | mean vol of the next block |
|---|---|---|---|---|---|
| low | 1.0 | 88.9 % | 93.1 % | 88.9 % | 1.13x |
| high | 3.3 | 11.0 % | 43.1 % | 11.0 % | 2.46x |
| extreme | 23.5 | 0.1 % | 8.3 % | 0.1 % | 7.44x |

Transition matrix (rows = from low / high / extreme):
low -> 0.931 / 0.069 / 0.001; high -> 0.563 / 0.431 / 0.006; extreme -> 0 / 0.917 / 0.083.

## Reading it

Volatility clusters: a high-volatility block is followed by another one 43 % of the
time against 11 % if blocks were independent, and the block after a high block has
2.5x the median volatility versus 1.1x after a low block. The regime therefore
carries information about the next four hours. The "extreme" cluster is about 9 blocks (0.1 %), concentrated in thin low-cap
coins (MEMEUSD, PORTALUSD and a few others spike to 40-70x their median block
volatility). Its 8.3 % persistence rests on that handful of observations, so treat it
as outliers rather than a regime. Caveats: 17 days of one market phase, all pairs pooled
(market-wide events appear as many simultaneous high blocks), no volume or session
split, and k = 3 was chosen, not tested against other k.
