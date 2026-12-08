# Turnover penalty for paper evolve fitness (jobs #1994 / #4707)

Paper only. Read-only on cached OHLC; no live path touched.

`krakenbot/evolve/turnover_fitness.py`: `turnover` (round trips per day), `fitness_with_turnover` (the live
`fitness_ablation` terms minus `weight * turnover`, default weight 0.15) and `compare_weights`
(rank shift of each weight against weight 0). The live fitness only penalises trades above 100, which a
17-day run never reaches, so turnover is currently free. Replaces the earlier done jobs #1994/#2996, which
left a 4-line `0.05 * turnover` helper in `src/paper_fitness.c` and a 6-line no-op
(`src/paper/evolve/turnover_cost.c`), plus `docs/fitness-turnover.md`, which contains the job prompt rather
than a document. Tests: `tests/krakenbot-turnover-fitness.sh` (8 tests).

Run: `python3 -m krakenbot.evolve.turnover_fitness ~/cios/data/ohlc/*_15.csv`

## Result (2026-12-08): 93 candidates = SMA 10/30 per Kraken pair, 15m, 0.26 % fee

Turnover per day: median 1.87, 90th percentile 2.07, max 3.15.

| weight | Kendall tau vs weight 0 | top-5 overlap | winner changes |
|---|---|---|---|
| 0.05 | 0.9986 | 1.0 | no |
| 0.15 | 0.9967 | 1.0 | no |
| 0.5 | 0.9855 | 1.0 | no |
| 1.5 | 0.9701 | 1.0 | no |

## Reading it

- On this population the penalty barely reorders anything, even at weight 1.5 (tau 0.97), because all
  candidates trade at nearly the same rate: one fixed SMA pair on 15m bars gives 1.9 round trips a day.
- The term matters when the population spans very different trading rates (for example SMA 5/30 against 20/100,
  or the Hull crossover that trades about 2.6 times as often); a unit test shows the busy candidate losing
  the top spot as the weight grows.
- Caveats: about 17 days, one regime; the default weight 0.15 comes from the original job text, not from a fit.
