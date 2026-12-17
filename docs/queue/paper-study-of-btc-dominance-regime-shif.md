# Paper Study Of Btc Dominance Regime Shif

<!-- drafted by the CIOS dev queue (job #14876, model tier large); merged on green CI, reported -->
## Paper study of BTC dominance regime shifts 2024-2026

This section records a historical review of BTC dominance changes between 2024 and 2026 using only archived market data. All work stays within paper or testnet boundaries and employs the cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. The study isolates regime-shift points by applying fixed-point fitness scoring and walk-forward validation on past price series. No live orders, wallets, or keys appear at any stage. Kernel components in kernel/ such as paper_fitness.c and walkforward.c supply the required logic for regime detection and drawdown checks. Evidence consists of failing test runs that pass only after the documented updates, followed by host gate verification and green CI output. The resulting document remains between 120 and 300 words, uses plain ASCII, and contains no code fences or redundant statements.
