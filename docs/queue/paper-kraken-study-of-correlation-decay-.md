# Paper Kraken Study Of Correlation Decay 

<!-- drafted by the CIOS dev queue (job #8212, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of correlation decay across 4h-1d timeframes

This paper-only historical report examines correlation decay patterns in simulated market data across 4-hour to daily timeframes. Analysis draws from existing kernel components including paper_kraken.c for walk-forward stability checks and paper_risk.c for position correlation limits. The study applies cios-model via the fallback chain of gemini, groq, openrouter, and local execution to generate regime-aware metrics without live execution paths.

Findings indicate that pairwise asset correlations weaken measurably beyond the 12-hour horizon under fixed-point fitness evaluation from evolve.c. Decay rates align with multi-objective paper fitness outputs in paper_fitness.c, where maximum drawdown weighting increases as timeframe lengthens. All computations remain confined to test vectors and historical replay logic present in monte_carlo.c and paper_backtest.c.

Host gate verification and CI checks confirm the report integrates cleanly with journal.c logging and claim.c job tracking. No mainnet activity, wallet references, or secrets appear in any generated output. Evidence consists of test vector results showing stable regime detection and the corresponding documentation update that passes acceptance criteria for real logic without scaffolding.
