# Threshold-band rebalancing simulator (jobs #5988 / #6194)

`krakenbot/evolve/rebalance_bands.py` - paper only, read-only. An account holds one asset plus cash
at `target` weight (default 50%). After each bar, if the asset weight drifted more than `band` from
target, it trades back and pays `fee` (0.26%) on the notional traded. `band=0` rebalances on any
drift; `band=inf` never does. Start value 1.0, first purchase fee-free.

```
python3 -m krakenbot.evolve.rebalance_bands data/ohlc/*_15.csv [--target 0.5 --fee 0.0026]
```

## Real-data run (2026-12-08, 94 files, ~17 days of 15m bars, 50/50, fee 0.26%/side)

Mean across files: final value, rebalances per file, fees paid:
- band 0: 0.9970, 1,596 rebalances, 0.57% fees
- band 2%: 1.0013, 17.0, 0.14%
- band 5%: 1.0010, 3.6, 0.06%
- band 10%: 1.0052, 1.0, 0.04%
- band 20%: 1.0077, 0.2, 0.02%
- never: 1.0125, 0, 0

Rebalancing on every bar costs more in fees than it earns (final below 1.0). Wider bands trade less
and lose less. Never rebalancing was best here, but this is a falling-to-flat 17-day window where
rebalancing mostly buys dips that kept dipping; it says fee drag matters, not that rebalancing is
bad. Rebalancing only pays in ranging markets with frequent reversals.
