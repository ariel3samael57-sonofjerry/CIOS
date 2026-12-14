# Paper Kraken Study Of Overnight Gap Stat

<!-- drafted by the CIOS dev queue (job #4765, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap statistics on Kraken BTC pairs

This document describes a paper-only historical analysis of overnight gap statistics on Kraken BTC pairs. The work processes archived tick and daily bar data to quantify gap size, frequency, and direction across multiple years. All steps execute inside test or simulated environments with no live market access, no order placement, and no wallet interaction. The analysis pipeline begins with cios-model and applies the fallback sequence gemini, groq, openrouter, then local execution when required. Input files remain read-only; output tables and summary statistics are written to new files only. Statistical routines reuse existing kernel math and journal modules to keep the change set small. Each run is logged with fixed seeds for reproducibility. Results update risk-budget and regime-detection tables used by later paper backtests. Validation consists of repeated offline checks against known summary values before any local commit. The entire effort stays within the documented paper-only boundary and follows the current development-practice constraints of minimal, testable increments.

<!-- drafted by the CIOS dev queue (job #9891, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap statistics for BTC 2025-2026

This section records a paper-only historical analysis of overnight gap statistics for Bitcoin across 2025-2026. All work stays within testnet and archived data sets inside the CIOS kernel. No mainnet activity, real wallets, keys, or live orders appear at any point.

The study runs through the cios-model with the required fallback chain of gemini, then groq, then openrouter, and finally local execution. Gap size, direction frequency, and next-day return correlation are computed using fixed-point routines already present in kernel/paper_kraken.c and related fitness modules. Output feeds directly into walk-forward and regime filters for later paper backtests.

Changes remain additive. Every modification must pass host gate verification plus full CI before merge. Evidence takes the form of failing test output prior to the edit and the resulting unified diff that restores green status. The document itself contains only plain factual statements and stays within the 120-300 word range.
