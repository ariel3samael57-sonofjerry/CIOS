# Partial profit-target scaling (jobs #5114 / #4767 / #5798)

`krakenbot/evolve/partial_profit.py` — paper only, read-only on cached Kraken OHLC CSVs.
Sells `frac` of the position when the high reaches `entry*(1+target)`; the rest rides a trailing
stop (optionally never below entry after the first leg). Conservative bar semantics: stop wins
over a target hit in the same bar, gap-down fills at the open, target is a limit filled at
`max(target, open)`. Entries are SMA 10/30 cross-ups, one trade at a time, 0.26%/side fee,
96-bar time exit, 2% trail.

```
python3 -m krakenbot.evolve.partial_profit data/ohlc/*_15.csv
```

## Real-data run (2026-12-08, 93 files, ~17 days, 15m)

| Rule | Trades | Mean/trade | Win rate |
|---|---|---|---|
| no_scale | 2426 | -0.499% | 25.8% |
| half at 1% | 2480 | -0.589% | 28.4% |
| half at 2% | 2426 | -0.568% | 33.7% |
| half at 3% | 2426 | -0.559% | 26.1% |
| half at 2%, no break-even | 2426 | -0.568% | 33.7% |

Scaling out raises the win rate (25.8% -> 33.7% at 2%) but lowers the mean per trade on this
sample, because it caps the rare large winners (best trade 81% -> 41%). The entries lose after
fees either way; scale-out changes the shape of results, not the sign. The break-even option made
no measurable difference at a 2% trail.
