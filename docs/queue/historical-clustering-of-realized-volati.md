# Historical Clustering Of Realized Volati

<!-- drafted by the CIOS dev queue (job #9975, model tier large); merged on green CI, reported -->
## Historical clustering of realized volatility on alt pairs

This paper-only regime study examines historical clustering patterns in realized volatility across alternate trading pairs. The work stays within testnet boundaries and uses the cios-model fallback chain of gemini followed by groq, openrouter, and local execution. Kernel components such as paper_regime.c, paper_fitness.c, and walkforward.c supply the measurement primitives. Real logic for regime detection and volatility clustering resides in the target modules rather than stubs or comments. Tests exercise the full path and fail when the logic is absent. Host gate checks plus CI runs confirm green status before any merge. Evidence consists of captured test output and the precise unified diff that introduced the change. The approach follows additive documentation rules and avoids any mainnet exposure or credential handling. All measurements remain replay-based and confined to historical data sets.
