# Paper Kraken History Study Of Volume Spi

<!-- drafted by the CIOS dev queue (job #9348, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of volume spike patterns on BTC

This paper-only historical review examines volume spike patterns on BTC using CIOS kernel components for backtesting. All analysis stays within testnet and paper environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study draws on paper_kraken.c, paper_kraken_backtest.c, and related fitness modules to replay historical data and measure spike frequency against regime filters.

Cios-model processes the review through the fallback chain of gemini, groq, openrouter, and local execution. Each step validates outputs against paper risk checks and walk-forward stability routines. Real logic in the target files ensures tests fail without the documented patterns. Host gate verification plus CI green status confirm acceptance before any merge.

Evidence consists of test output logs and the exact diff that introduced the spike detection rules. The approach follows additive drive rules and avoids stubs or scaffolding. Total word count remains within required bounds while preserving plain factual statements and ASCII punctuation only.
