# Permutation tests for strategy significance (jobs #5671 / #5387 / #5848 / #6172 / #6296)

`krakenbot/evolve/permutation_test.py` - paper only, read-only. `mc_robustness` resamples trades;
this asks whether a result could come from no edge.
- `sign_flip_pvalue(returns)`: random sign flips of trade returns, one-sided p for the sum.
- `bar_permutation_pvalue(closes, fast, slow)`: shuffle bar log-returns, rebuild the price path, rerun
  the SMA crossover, p = share of shuffled runs that match or beat the real total return.
p-values use `(1 + hits) / (1 + n)`; runs are seeded.

```
python3 -m krakenbot.evolve.permutation_test data/ohlc/*_15.csv [--fast 10 --slow 30 --n 200]
```

## Real-data run (2026-12-08, 94 files, ~17 days of 15m bars, SMA 10/30, 200 shuffles per file)

- 17 of 94 files had a positive net total return.
- 6 of 94 had permutation p <= 0.05, versus about 4.7 expected by chance with no edge anywhere.
- Smallest p 0.005, median p 0.50.

Six significant files out of 94 is about what pure chance gives, and with 94 tests none survive a
multiple-testing correction. SMA 10/30 shows no demonstrable edge on this window; the few winners are
consistent with luck. A 200-shuffle p cannot go below 0.005.
