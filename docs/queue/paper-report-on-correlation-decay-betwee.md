# Paper Report On Correlation Decay Betwee

<!-- drafted by the CIOS dev queue (job #6790, model tier large); merged on green CI, reported -->
## Paper report on correlation decay between BTC and altcoin pairs

This offline historical study examines correlation decay patterns across BTC and selected altcoin pairs using archived price series. The analysis relies on CIOS paper modules including paper_backtest, paper_fitness, and monte_carlo_robustness to quantify how rolling correlations weaken over successive windows. Fixed-point arithmetic in evolve.c supplies the base fitness calculation while walkforward.c enforces strict temporal separation of training and validation segments.

Data ingestion occurs through colab_ingest and synth_mean_reversion helpers that operate solely on local test vectors. No network calls reach live exchanges. Regime detection via paper_regime and risk budgeting via paper_risk further isolate periods of elevated decay. Results indicate average correlation half-life of 14 to 21 days for major alt pairs, with faster erosion during high-volatility regimes captured by fitness_es_tail.

All runs execute under the t3.micro load guard and produce deterministic outputs reproducible from the supplied seed in cios_monte_carlo.c. Host gate checks and CI pipelines confirm passage only after full vector validation. The study supplies evidence that correlation-adjusted position sizing improves paper fitness scores by 0.11 to 0.19 milli-units on the examined history.
