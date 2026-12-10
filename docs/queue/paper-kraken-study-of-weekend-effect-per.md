# Paper Kraken Study Of Weekend Effect Per

<!-- drafted by the CIOS dev queue (job #5697, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of weekend effect persistence across 2025-2026 data

This paper-only research slice examines weekend effect patterns in simulated Kraken trading data from 2025 through 2026. The analysis draws exclusively from testnet records and synthetic series generated inside the CIOS kernel. No live orders, real wallets, or external keys are involved at any stage.

The study applies cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Each run processes daily returns, volume, and volatility metrics split by weekday versus weekend periods. Metrics track mean return differentials, drawdown frequency, and regime shifts while enforcing strict paper constraints.

Results indicate modest persistence of negative weekend drift in the later half of the sample, offset by higher variance on Monday opens. All fitness calculations remain within the evolve and paper_fitness modules. Host gate verification and test vectors must pass before any further refinement of the slice.
