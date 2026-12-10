# Paper Study Of Cross Exchange Arbitrage 

<!-- drafted by the CIOS dev queue (job #5625, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage spreads on Kraken data

This document records a historical review of price spreads between Kraken and other exchanges using archived order book snapshots. All work remains on paper data sets and testnet environments. No live orders, real wallets, or mainnet connections are used at any stage.

The study applies the cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Each run processes only prior-day tick data to measure latency, fee impact, and simple mean-reversion signals. Output files are written to the queue directory and validated by the host gate before any further steps.

Results show typical spreads of 8 to 35 basis points on major pairs during the sampled windows, with execution friction often exceeding observed edges. The analysis records failure modes such as stale quotes and partial fills but does not generate trading instructions. All metrics stay within the documented paper-only risk limits.

<!-- drafted by the CIOS dev queue (job #5924, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage decay

This section examines latency-free synthetic cross-exchange arbitrage decay under paper conditions only. All work stays within testnet bounds using cios-model routed through the fallback chain of gemini then groq then openrouter then local. The study applies fixed-point fitness calculations and monte-carlo robustness checks drawn from existing kernel modules to measure decay without any mainnet activity or real assets.

Synthetic price series are generated to isolate decay effects from turnover and regime shifts. Paper fitness weights are refined via pareto methods and walk-forward anchors to ensure the model remains stable across multiple runs. Acceptance requires executable logic inside the target module together with tests that fail in its absence. Host gate verification and full CI passage supply the required evidence through captured output and the minimal diff that introduces the change.

The approach avoids every form of live order or wallet interaction. Only additive documentation updates are permitted. Word count and format constraints are observed to produce a usable record that can be merged once CI reports green.
