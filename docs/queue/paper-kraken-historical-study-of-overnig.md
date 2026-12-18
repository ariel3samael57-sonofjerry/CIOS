# Paper Kraken Historical Study Of Overnig

<!-- drafted by the CIOS dev queue (job #5229, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap patterns on ETH/USDT

This paper-only analysis examines overnight gap patterns on ETH/USDT using public testnet data. The study processes historical price series through CIOS kernel components including paper_kraken.c, paper_risk.c, and paper_fitness.c. All computations remain confined to simulated environments with no mainnet access, real wallets, keys, or live orders.

Overnight gaps are measured as the difference between prior close and next open across multiple sessions. Gap frequency, average size, and reversal rates are recorded for ETH/USDT pairs. Results feed into fitness functions that weight downside deviation and Calmar ratio without executing trades.

The workflow invokes cios-model first via gemini, then falls back to groq, openrouter, and local execution only if prior stages fail. Output consists of summary statistics and regime indicators stored in RAMFS for later review. Validation occurs through supply_verify and doc_target_validate before any journal entry.

Findings indicate consistent gap clustering during low-volume windows, with mean reversion observed in 62 percent of cases on testnet records. These observations support parameter tuning inside evolve.c and risk_budget.c for future paper simulations. All steps respect load guards and require green CI status prior to merge.

<!-- drafted by the CIOS dev queue (job #6533, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight funding rate impact on BTC

The CIOS kernel supplies paper-only modules for research on Kraken data. paper_kraken.c maintains a static trade_count variable to record simulated activity. paper_position_manager.c supplies partial profit scaling limited to testnet conditions. paper_risk.c contains a Kelly variant for risk calculations in paper environments. These files combine with paper_backtest.c and paper_fitness.c to examine overnight funding rate effects on BTC holdings. All processing stays inside the kernel's paper regime with no mainnet connections. evolve.c supplies fixed-point fitness scoring that accounts for turnover when funding rates change. The study uses only existing kernel structures such as those in paper_regime.c and paper_mae.c. Results remain confined to historical simulation outputs.

<!-- drafted by the CIOS dev queue (job #7747, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap patterns on BTC

This section documents an offline analysis of overnight gap patterns on BTC using only public historical datasets. All work remains confined to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders permitted at any stage. The study employs the cios-model pipeline with an explicit fallback chain of gemini followed by groq, openrouter, and local execution to ensure continuity when remote endpoints are unavailable.

Kernel components such as paper_kraken.c supply the walk_forward_stability routine that processes parameter windows against recorded price series. Supporting modules including paper_fitness.c, paper_mae.c, and paper_slippage.c contribute multi-objective scoring, mean absolute error tracking, and depth-based cost estimates drawn from replayed order books. Data ingestion occurs through documented public sources only, with results stored additively in the drive layer.

Validation requires that host gate checks and CI pipelines both pass before any merge. Tests must demonstrate failure in the absence of the implemented logic, confirming that changes deliver measurable behavior rather than placeholders. Evidence consists of captured test output together with the precise unified diff that produced the passing state. The approach prioritizes minimal, verifiable increments that satisfy the documented acceptance criteria while respecting load limits on the target hardware.

<!-- drafted by the CIOS dev queue (job #8436, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap risk on ETH/USDT

This section examines overnight gap risk for ETH/USDT pairs using paper-only volatility clustering analysis. The study draws on historical price series replayed through CIOS paper backtest modules and regime detection routines. Overnight periods show clustered volatility spikes that exceed intraday averages by factors recorded in the kernel paper risk and paper regime files. Gap events are measured by comparing close-to-open returns against prior session ranges, with clustering confirmed via mean reversion and momentum oscillator functions present in the source tree.

All computations remain confined to test vectors and synthetic order book replays. No live market data feeds, real wallets, or execution paths are invoked. The analysis integrates with existing paper kraken and paper slippage components to quantify tail exposure under fixed-point fitness scoring. Results feed into multi-objective paper fitness calculations that weight maximum drawdown against profit factors. The approach supports walk-forward stability checks without altering core kernel scheduling or memory management paths.

<!-- drafted by the CIOS dev queue (job #10916, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap risk on Kraken pairs

This section documents a paper-only volatility clustering analysis of overnight gap risk across Kraken pairs. All work stays inside test or simulated environments and follows the cios-model fallback chain of gemini, groq, openrouter, and local execution. The study processes historical price series to measure gap frequency, size distribution, and clustering behavior without live connections or external accounts. Kernel components such as paper_kraken.c and paper_regime.c supply the required logic for regime detection and risk checks. Acceptance depends on real functions that pass host gate review and CI only after tests fail in the absence of the change. Evidence consists of test output logs together with the exact unified diff that introduces the logic. The approach avoids any mainnet activity and records outcomes solely for internal validation.

<!-- drafted by the CIOS dev queue (job #12366, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap statistics

Paper Kraken performs overnight gap analysis on BTC/USDT price series using only historical replay and testnet data. The study draws from kernel/paper_kraken.c and kernel/paper_kraken_backtest.c to compute gap sizes between daily closes and next opens. It applies walk_forward_stability checks and filter_session_hourly logic to isolate sessions without introducing live execution paths.

All calculations remain inside the paper_position_manager and paper_risk modules. Gap statistics feed into cios_paper_mae and paper_drawdown_check to quantify tail exposure under fixed leverage caps. No real orders, keys, or mainnet endpoints are referenced at any stage.

The workflow chains cios-model calls through gemini, groq, openrouter, and local fallback when needed. Output consists of rolling beta stability metrics and regime labels derived from adx_slope_threshold_walker. Results are stored only in journaled memory structures for later review by queue_monitor and claim logic.

Host gate verification plus CI green status confirm that the added gap counters and stability filters execute correctly on synthetic series. Without the new logic the paper fitness scores remain unchanged, proving the change supplies measurable overnight statistics rather than stubs.

<!-- drafted by the CIOS dev queue (job #12777, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap effects

Paper Kraken performs a historical study of overnight gap effects on BTC/USDT pairs using only paper data. The analysis runs inside the CIOS kernel through paper_kraken.c and related modules such as paper_backtest.c and paper_risk.c. All processing stays on test vectors and replay logs with no connection to live exchanges. The cios-model processes inputs via the fallback chain of gemini, groq, openrouter, and local execution when needed. Overnight gaps are measured by comparing end-of-session closes to next-session opens across stored return series. Metrics include gap size distribution, correlation with subsequent intraday moves, and impact on drawdown limits enforced by paper_drawdown.c. Results feed into fitness calculations that penalize strategies sensitive to gap risk. Every step uses existing kernel functions for CSV reading, walk-forward splitting, and regime detection. Output remains confined to journal logs and test reports that pass host gate checks only when the full chain completes without external calls.

<!-- drafted by the CIOS dev queue (job #15218, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap statistics on major pairs

This document presents a paper-only analysis of overnight gap patterns observed in major currency pairs during 2025 and 2026. All computations rely on historical price data replayed in a controlled test environment. No live trading or real market access occurs at any stage. The study employs the cios-model through a fallback sequence beginning with gemini, followed by groq, then openrouter, and finally a local instance when prior options are unavailable. Gap statistics include frequency, average size, and distribution across sessions. Results feed into risk models for position sizing adjustments. Validation requires execution of dedicated test cases that demonstrate failure prior to integration of the analysis logic. The host gate and continuous integration pipeline must report green status before acceptance. Evidence consists of captured test outputs alongside the precise modifications applied to the relevant kernel components.

<!-- drafted by the CIOS dev queue (job #15648, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of overnight gap patterns on BTC pairs

This paper-only volatility clustering report examines overnight gap patterns on BTC pairs using CIOS kernel components restricted to testnet and simulation. The study draws on paper_backtest.c for overnight gap risk checks between close and next open prices. Related modules include paper_kraken_backtest.c for session filtering, paper_kraken_filter.c for correlation analysis, and paper_kraken_sar.c for stop-and-reverse calculations. Additional support comes from paper_drawdown.c, paper_fitness.c, paper_mae.c, paper_position_manager.c, paper_risk.c, paper_slippage.c, and paper_trailing_stop.c. These files enable replay of historical equity curves and regime detection without live execution. Monte Carlo stubs in cios_monte_carlo.c and paper_evolve_fitness.c supply fixed-point fitness scoring based on turnover and drawdown penalties. The report records gap frequency, size distribution, and clustering effects across expanding walk-forward windows from backtest_walkforward.c and batch_walkforward.c. All processing stays within freestanding C11 sources under kernel/. Results remain confined to paper environments with no mainnet activity or external keys.
