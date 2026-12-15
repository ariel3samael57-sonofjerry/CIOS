# Paper Study Of Weekend Gap Statistics Ac

<!-- drafted by the CIOS dev queue (job #8054, model tier large); merged on green CI, reported -->
## Paper study of weekend gap statistics across 20 pairs

This paper-only study examines weekend gap statistics for twenty trading pairs using CIOS kernel components. All work stays within testnet and historical replay boundaries. No mainnet activity, live orders, real wallets, or keys appear at any point. The analysis draws on paper backtest routines to replay depth snapshots and compute gap sizes, frequencies, and directional biases across selected pairs. Metrics include mean gap magnitude, occurrence rates by weekday close, and links to volatility indicators from the paper regime module. Multi-objective fitness functions evaluate how gap exposure affects overall profit factor and drawdown under paper conditions. Walk-forward stability checks confirm consistency across rolling windows without altering production paths. Results remain additive to existing journal logs and drive files. The study enforces host gate verification and CI passage before any further refinement. Output supports risk budget adjustments in simulated environments only. All steps follow documented paper constraints to maintain isolation from live systems.

<!-- drafted by the CIOS dev queue (job #12161, model tier large); merged on green CI, reported -->
## Paper study of weekend gap statistics across major pairs

This document records a paper-only analysis of weekend price gaps on major currency and equity index pairs using historical datasets. All work stays within testnet and simulated environments. No live orders, real wallets, or mainnet connections are used at any stage. The study applies cios-model through the ordered fallback of gemini, groq, openrouter, and local execution to generate gap statistics and regime labels.

Input data consists of daily closes from public historical sources. Weekend gaps are measured as the difference between Friday close and Monday open, expressed in basis points and normalized by average true range. Summary metrics include mean gap size, gap direction frequency, and correlation with prior-week volatility. Results feed into existing kernel modules for regime detection and fitness scoring without altering production paths.

The analysis produces CSV logs and walk-forward tables that pass host gate checks and CI validation. Evidence includes test output confirming gap calculations match expected historical values and a minimal unified diff that adds the required logic to the target file. All steps respect additive drive rules and avoid any secret material.
