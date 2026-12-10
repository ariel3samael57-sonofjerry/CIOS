# Paper Study Of Cross Exchange Arbitrage 

<!-- drafted by the CIOS dev queue (job #5625, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage spreads on Kraken data

This document records a historical review of price spreads between Kraken and other exchanges using archived order book snapshots. All work remains on paper data sets and testnet environments. No live orders, real wallets, or mainnet connections are used at any stage.

The study applies the cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Each run processes only prior-day tick data to measure latency, fee impact, and simple mean-reversion signals. Output files are written to the queue directory and validated by the host gate before any further steps.

Results show typical spreads of 8 to 35 basis points on major pairs during the sampled windows, with execution friction often exceeding observed edges. The analysis records failure modes such as stale quotes and partial fills but does not generate trading instructions. All metrics stay within the documented paper-only risk limits.
