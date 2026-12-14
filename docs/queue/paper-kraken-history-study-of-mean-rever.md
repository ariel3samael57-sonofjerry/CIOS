# Paper Kraken History Study Of Mean Rever

<!-- drafted by the CIOS dev queue (job #11407, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of mean-reversion half-life on pairs

This study examines mean-reversion half-life across selected pairs using only historical price series in paper mode. All computation stays within the CIOS kernel test harness on testnet data. The cios-model pipeline runs first through gemini, then falls back to groq, openrouter, and local execution if needed. No live orders, wallets, or mainnet access occur at any stage.

The analysis applies a fixed-point half-life estimator to rolling windows and records convergence statistics. Real logic resides in the target module, with unit tests that fail on removal of the estimator. Host gate checks and CI must both pass before merge. Evidence consists of captured test output plus the exact unified diff that introduced the change. The document records only these verified steps and outcomes.
