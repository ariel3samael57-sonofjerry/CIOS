# GA operators for paper evolve (jobs #6063 / #6065 / #6168 / #4785)

`krakenbot/evolve/ga_operators.py` - paper only. `genome.py` has gene bounds and clipping but no
recombination. This adds uniform, one-point and blend (BLX-alpha) crossover, Gaussian mutation with
a linearly decaying rate schedule, tournament selection, and `evolve` (elitist GA, fitness cache,
seeded). Genes: `name -> (lo, hi, is_int)`.

A real-data demo searches SMA fast/slow on pooled Kraken bars (fitness = mean net return per trade,
0.26%/side fee):

```
python3 -m krakenbot.evolve.ga_operators data/ohlc/*_15.csv [--seed 6063]
```

## Real-data run (2026-12-08, 94 files, ~17 days of 15m bars)

- Coarse grid (7 fast x 7 slow, 49 evaluations): best fast 16 / slow 80, -0.241% per trade.
- GA (pop 12, 10 generations, 50 distinct evaluations): best fast 19 / slow 71, -0.136% per trade.
  Best-per-generation: -0.231%, -0.231%, -0.168%, -0.136% from generation 3 on (elitism keeps it from getting worse).

The GA reached a better point than the grid for about the same number of evaluations because it can
land between grid values. Every candidate still loses after fees, so this shows the search works, not
that the strategy does. The best point comes from the same 17 days it was fit on (in-sample).
