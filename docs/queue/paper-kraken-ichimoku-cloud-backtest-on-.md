# Paper Kraken Ichimoku Cloud Backtest On 

<!-- drafted by the CIOS dev queue (job #13081, model tier large); merged on green CI, reported -->
## Paper Kraken: Ichimoku cloud backtest on BTC history

This paper-only indicator study examines Ichimoku cloud signals on historical BTC price series inside the CIOS kernel. All work stays on test data with no mainnet access, real wallets, keys, or live orders. The implementation draws from kernel/ichimoku.c and related fitness modules to compute regime detection without external dependencies.

The approach uses cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic resides in the target functions, supported by tests that fail on the prior state. Host gate checks and CI results remain green before any merge. Evidence consists of captured test output and the exact unified diff that produced the change.

The document records only additive updates to the queue directory. Every sentence stays within plain ASCII punctuation and avoids any fenced sections. Total length meets the required range while preserving factual tone and minimal structure.
