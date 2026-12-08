# Cross-sectional momentum ranking (jobs #6091 / #5894)

`krakenbot/evolve/momentum_rank.py` - paper only, read-only on cached Kraken OHLC CSVs. Every `hold`
bars, pairs are ranked by trailing `lookback`-bar return and the account holds the `top_n` equally
weighted (long only). `reverse=True` holds the worst `top_n` instead. Fee 0.26% per side on the traded
weight (old weights drifted first). The benchmark is the equal-weighted universe on the same schedule
and costs, so the difference isolates the ranking, not the market direction. The panel is aligned on
timestamps present in at least 40% of files, forward-filled; pairs covering under 90% are dropped.

```
python3 -m krakenbot.evolve.momentum_rank data/ohlc/*_15.csv [--lookback 288 --hold 96 --top-n 5]
```

## Real-data run (2026-12-08, 45 pairs on the common grid, 96-bar = 1 day hold, top 5)

Mean period return (total) versus equal-weight benchmark; periods beating the benchmark:
- lookback 96 (1 day): momentum -0.92% (-15.3%) vs bench -0.56% (-9.8%), 7 of 16 periods beat. Reversal +0.24% (+1.3%), 10 of 16.
- lookback 288 (3 days): momentum -1.49% (-20.3%) vs bench -0.83% (-12.2%), 6 of 14. Reversal +0.10% (-0.5%), 9 of 14.
- lookback 672 (7 days): momentum -2.14% (-19.8%) vs bench -1.17% (-12.2%), 3 of 10. Reversal -1.22% (-12.8%), 5 of 10.

Chasing last period's winners lost to the equal-weight universe at every lookback, and buying the
worst performers did better at 1-3 days (+0.8 to +0.9% per day over benchmark). It is 10-16 daily
periods in a falling market (benchmark itself lost 10-12%), so this is a hint of short-horizon
reversal among Kraken alts, not evidence of an edge. Reversal at 1 day also trades the whole top-5
each day, so a few illiquid names could be driving it.
