# Kelly variants for paper sizing (jobs #5120 / #5585 / #6027)

`krakenbot/evolve/kelly_variants.py` — paper only, read-only. `kelly_sizer.py` already has the
textbook win-rate/payoff formula; this adds sample-based variants:

- `optimal_fraction` — grid search for the fraction maximising realised mean log growth
  (no two-outcome assumption); 0 when there is no edge.
- `fractional(f, k)` — half-Kelly etc.
- `shrunk_fraction` — low quantile (default 25th) of the optimal fraction over bootstrap
  resamples, so a noisy edge gets a size near zero.
- `analyse`, `load_paper_returns` (journal pnl / entry*qty), `sweep` (SMA 10/30 per Kraken file).

```
python3 -m krakenbot.evolve.kelly_variants --journal krakenbot/data/journal.jsonl data/ohlc/*_15.csv
```

## Real-data run (2026-12-08, ~17 days of Kraken 15m, SMA 10/30, 0.26%/side fee)

| Sample | Trades | Mean/trade | Classic | Optimal f | Shrunk f |
|---|---|---|---|---|---|
| Paper journal | 32 | -0.63% | 0 | 0 | 0 |

SMA 10/30 across 92 pairs with >=10 trades: 17 have a positive optimal fraction; only 9 keep a
positive size after bootstrap shrinkage. The live paper journal has no edge on this sample, so
every Kelly variant sizes it at zero.
