# Historical Study Of Overnight Gap Statis

<!-- drafted by the CIOS dev queue (job #5501, model tier large); merged on green CI, reported -->
## Historical study of overnight gap statistics on 20 Kraken pairs

This paper-only study examines overnight gap statistics across twenty Kraken trading pairs using historical price data. The analysis focuses on gap size, frequency, and direction without any live execution or real capital exposure. All computations run inside the CIOS kernel environment through paper backtest modules and fitness evaluation routines.

Data selection covers major pairs with sufficient history to support regime detection and walk-forward checks. Overnight gaps are measured from prior close to next open, then aggregated by pair and market condition. Summary statistics include mean gap, standard deviation, maximum adverse move, and occurrence rate per weekday.

Results feed into risk budget allocation and mean-reversion signal filters already present in the kernel. No mainnet orders, wallet keys, or external accounts are involved at any stage. The study follows the established scheduler path that requires host gate approval and test passage before any further integration. Output remains limited to internal logs and documented metrics for later review.

<!-- drafted by the CIOS dev queue (job #10335, model tier large); merged on green CI, reported -->
## Historical study of overnight gap statistics on ETH/USDT 2024-2026

This paper-only research examines overnight gap patterns for ETH/USDT across 2024-2026 using CIOS kernel routines for simulation and measurement. All work stays within testnet bounds with no mainnet activity, real wallets, keys, or live orders permitted at any stage. The analysis applies fixed-point fitness scoring, walk-forward expansion, and regime filters drawn from existing kernel modules to quantify gap size, frequency, and downstream effects on equity curves. Portable allocators and journal logging support repeatable runs while Monte Carlo robustness checks evaluate stability under varied slippage and partial-fill models. Model inference follows the prescribed fallback chain of gemini then groq then openrouter then local execution. Output remains limited to historical replay statistics that feed paper risk budgets and position sizing stubs. Integration occurs only after host gate verification and green CI results confirm the added logic passes without stubs or scaffolding. The resulting metrics guide parameter selection for future paper backtests but carry no production implications.

<!-- drafted by the CIOS dev queue (job #11519, model tier large); merged on green CI, reported -->
## Historical study of overnight gap statistics on BTC spot

CIOS supports paper-only examination of overnight gap statistics on BTC spot price series. The study processes historical closes and opens through fixed test datasets inside the kernel. Gap size, direction frequency, and follow-through returns are computed without any external data feeds or live execution. Modules for backtesting and drawdown measurement supply the core logic. Regime filters classify sessions by volatility bands derived from the same series. All steps execute under testnet or simulated conditions only. Monte carlo runs assess stability of gap patterns across random subsets. Results remain internal to the kernel and never trigger orders or wallet actions. The workflow follows documented acceptance rules that require failing tests to pass only after the analysis change is applied. Host gates and CI checks confirm the paper boundary before any merge. This produces repeatable statistics on gap magnitude and occurrence rates while preserving strict separation from production environments.
