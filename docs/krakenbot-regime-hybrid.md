# Regime-switched breakout / mean-reversion hybrid (jobs #4741 / #5455)

`krakenbot/evolve/regime_hybrid.py` - paper only, read-only on cached Kraken OHLC CSVs. Kaufman efficiency
ratio (20 bars) picks the regime from bars up to the signal bar: trending (ER >= 0.3) trades a 20-bar
Donchian breakout (exit on a new 20-bar low); choppy (ER <= 0.15) buys a z-score <= -2 dip and sells at
z >= 0 or after 24 bars; the middle band stays flat. Long only, 0.26% per side fees. `compare` runs the
same two rules ungated for reference.

```
python3 -m krakenbot.evolve.regime_hybrid data/ohlc/*_15.csv [--er-hi 0.3 --er-lo 0.15]
```

## Real-data run (2026-12-08, 94 Kraken 15m files, about 17 days, per-trade net of fees)

- breakout always on:   2,344 trades, mean -0.223%, win rate 25.1%
- mean reversion always on: 3,099 trades, mean -0.635%, win rate 45.4%
- hybrid (ER 0.3 / 0.15): 2,152 trades, mean -0.108%, win rate 33.4%
- hybrid (ER 0.4 / 0.2): 2,335 trades, mean -0.092%, win rate 38.5%
- hybrid (ER 0.25 / 0.10): 1,954 trades, mean -0.098%, win rate 30.0%

Regime gating loses less per trade than either rule alone, but every variant is still negative after
0.52% round-trip fees. Thresholds were varied only over three pairs on the same data, so even the
improvement is not out-of-sample evidence. 17 days of a mostly falling market is a small sample; this is a
harness, not a profitable strategy.
