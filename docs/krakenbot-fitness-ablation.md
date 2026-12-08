# Fitness ablation test suite for paper evolve (jobs #3505 / #3647)

Paper only. `krakenbot/evolve/fitness_ablation.py` splits `backtest.fitness` into its four
terms (Sharpe/2, Sortino/2, -20 x max drawdown, -0.01 x trades over 100). The tests prove
the split reproduces the live function exactly, then check ablation (drop a term),
re-weighting, and rank change (Kendall tau, top-k overlap, winner change).
Tests: `tests/krakenbot-fitness-ablation.sh` (11 tests).

Run: `python3 -m krakenbot.evolve.fitness_ablation ~/cios/data/ohlc/*_15.csv`

## Result (2026-12-08, 93 candidates = SMA 10/30 trades per Kraken pair, top-5)

| change | Kendall tau vs live ranking | top-5 overlap | winner changes |
|---|---|---|---|
| drop Sharpe | 0.818 | 1.0 | no |
| drop Sortino | 0.837 | 0.8 | yes |
| drop drawdown | 0.766 | 0.8 | no |
| drop trade penalty | 1.000 | 1.0 | no |
| drawdown weight x0.5 | 0.897 | 0.8 | no |
| drawdown weight x5 | 0.674 | 0.8 | no |
| Sortino only | 0.939 | 0.8 | no |

## Reading it

The drawdown term reorders the population the most (tau 0.77 when removed, 0.67 at
5x weight), so it is the weight worth tuning. Dropping the trade penalty changes
nothing here only because these candidates make fewer than 100 trades; it is not
evidence the term is useless. Removing Sortino is the only ablation that changes the
winner. Rankings stay broadly stable (tau > 0.65 everywhere), so no single term
dominates this population. The sample is about 17 days of one regime.
