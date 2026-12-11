# Paper Study Of Seasonal Patterns In Btc 

<!-- drafted by the CIOS dev queue (job #7624, model tier large); merged on green CI, reported -->
## Paper study of seasonal patterns in BTC trading

This paper-only study examines seasonal patterns in BTC trading within the CIOS kernel. All work stays on testnet or simulated data sets. No mainnet activity, real wallets, keys, or live orders occur at any stage. The cios-model runs with an explicit fallback chain of gemini then groq then openrouter then local execution. Supporting modules such as paper_backtest.c, paper_fitness.c, paper_regime.c, and walkforward.c supply the required logic for backtesting and metric collection. Seasonal signals are evaluated through multi-objective fitness scores that incorporate profit, drawdown, and stability measures on historical test vectors. Acceptance requires functional changes inside the target files, tests that fail without those changes, and passage through the host gate plus CI. Evidence takes the form of test output logs together with the exact unified diff that produced the result. The study remains additive and respects all load and format guards.
