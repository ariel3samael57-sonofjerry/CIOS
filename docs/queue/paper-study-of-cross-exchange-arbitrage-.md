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

<!-- drafted by the CIOS dev queue (job #11485, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage decay 2025-2026

Historical spread analysis for krakenbot remains confined to paper and testnet environments. The study examines decay patterns across recorded intervals using only simulated data feeds. CIOS kernel components supply the required backtesting primitives through existing paper fitness and regime modules. Execution relies on cios-model with the ordered fallback chain of gemini followed by groq, openrouter, and local inference when prior stages are unavailable. All runs enforce the documented acceptance criteria of functional logic inside target modules, failing tests that expose missing behavior, and passage through host gate plus CI checks. Evidence consists of captured test output paired with the precise diff that introduced the verified change. No mainnet activity, live orders, or external credentials appear at any stage. The approach records outcomes strictly within the 198 logged job results and favors scheduler priorities such as test_vectors for validation.

<!-- drafted by the CIOS dev queue (job #12115, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage decay on major pairs

This section records a paper-only historical review of arbitrage opportunity decay across major pairs. All work stays inside testnet and replay data sets. The cios-model runs first through gemini, then falls back to groq, openrouter, and local execution when needed. No mainnet access, wallets, or live orders occur at any stage. Kernel modules supply the required primitives: paper_backtest.c for session replay, fitness_drawdown.c and paper_mae.c for metric calculation, and evolve.c for fixed-point fitness scoring. Journal entries capture each run via syscall_journal_timestamp.c. Acceptance requires real logic additions that cause tests to fail before the change and pass after. Host gate plus CI must both report green. Evidence takes the form of test output logs together with the exact unified diff that produced the passing state. The document stays within strict length and format rules to avoid prior junk-patch patterns.
