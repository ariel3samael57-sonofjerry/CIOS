# Execution latency impact (jobs #5479 / #4920 / #6224)

`krakenbot/evolve/execution_latency.py` - paper only, read-only on cached Kraken OHLC CSVs. The SMA
crossover signal is known at the close of bar `i`. `delay=0` fills at that close (the paper engine's
optimistic assumption); `delay=d>=1` fills at the open of bar `i+d` (1 = next bar open). Entries and
exits are delayed alike; fee 0.26%/side.

```
python3 -m krakenbot.evolve.execution_latency data/ohlc/*_15.csv
```

## Real-data run (2026-12-08, 94 files, ~17 days of 15m bars, SMA 10/30)

Mean net return per trade, change vs delay 0, win rate:
- delay 0 (same close): -0.349%, n=2,986, 21.5%
- delay 1 (next open): -0.332%, +0.017% better, 22.0%
- delay 2: -0.375%, 0.026% worse, 22.0%
- delay 4 (one hour): -0.350%, 0.001% worse, 24.2%

Delaying fills by up to an hour changed the mean by less than 0.03% either way, which is noise next
to the 0.52% round-trip fee. This is not evidence that latency is harmless: the strategy has no edge to
lose, 15m bars are coarse, and a fast breakout strategy would be hit much harder. Re-run on any
candidate that shows a positive net edge before trusting same-close fills.
