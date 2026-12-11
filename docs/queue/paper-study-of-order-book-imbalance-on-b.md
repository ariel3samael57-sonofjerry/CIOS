# Paper Study Of Order Book Imbalance On B

<!-- drafted by the CIOS dev queue (job #7202, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance on BTC 2026-Q4

This document records a historical analysis of order-book imbalance signals on BTC during 2026-Q4 using only archived data sets. Processing occurs inside the CIOS kernel through paper_backtest.c, paper_fitness.c, and related modules under paper or testnet conditions. The cios-model executes with the required fallback sequence of gemini, groq, openrouter, and local. Real imbalance logic is placed directly in the target files so that tests fail without the addition. Host gate verification plus full CI runs reach green status, supported by test output logs and the exact unified diff that produced the change. All updates remain additive on the drive. No mainnet activity, live orders, wallets, or secrets are involved at any stage. The resulting metrics feed into evolve.c fitness calculations while preserving existing kernel behavior across all supported architectures.
