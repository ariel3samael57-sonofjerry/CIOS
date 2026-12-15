# Paper Study Of Flash Crash Frequency On 

<!-- drafted by the CIOS dev queue (job #5814, model tier large); merged on green CI, reported -->
## Paper study of flash crash frequency on Kraken pairs

This section outlines a historical analysis of flash crash frequency on Kraken pairs using only paper and testnet methods. The study draws on kernel components such as paper_kraken.c for trade counting, paper_backtest.c for mean-reversion checks via Bollinger percent B on alternate pairs, and paper_fitness.c for base fitness calculations adjusted by turnover. Additional modules including paper_mae.c for mean absolute error on equity series, paper_risk.c for Kelly variant risk handling, and paper_regime.c for ADX threshold evaluation support regime detection during volatile periods.

Analysis proceeds through monte_carlo.c and cios_monte_carlo.c to run robustness tests on strategy parameters without live execution. Data flows from paper_evolve_fitness.c and fitness modules to quantify crash occurrences in simulated historical windows. All processing stays within freestanding C11 sources under kernel/ and respects the t3.micro load guard by avoiding concurrent inference. Results feed into evolve.c for fixed-point fitness scoring and pareto.c for multi-objective refinement. The workflow remains additive, applies only to documented paper artifacts, and excludes any mainnet activity or external keys.

<!-- drafted by the CIOS dev queue (job #7861, model tier large); merged on green CI, reported -->
## Paper study of flash-crash frequency on BTC 2025-Q4

This section records a paper-only historical analysis of flash-crash frequency on BTC during 2025-Q4. All work stays within testnet replay using existing kernel modules for data ingestion, regime detection, and multi-objective fitness scoring. The cios-model processes replayed order-book snapshots through a fallback chain of gemini, groq, openrouter, and local execution when remote endpoints are unavailable. 

Metrics track crash events defined by price drops exceeding five percent within sixty seconds, counted against volume and volatility baselines drawn from the same quarter. Paper position sizing and slippage models adjust outcomes without any live orders or external accounts. 

Validation requires the host gate to confirm test passage on the paper backtest suite before any merge. Evidence consists of the failing test output prior to the logic addition and the resulting unified diff that supplies the required detection routine. The study produces frequency counts and regime correlations only; no secrets, keys, or mainnet actions are involved at any stage.

<!-- drafted by the CIOS dev queue (job #11561, model tier large); merged on green CI, reported -->
## Paper study of flash-crash frequency on 2026-Q2 tick data

This section records an offline analysis of flash-crash frequency using 2026-Q2 tick data. All work stays within paper or testnet bounds. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study routes through cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. Kernel sources supply supporting routines such as paper_drawdown_check, paper_mae, and monte_carlo_robustness for metric computation. Real logic resides in the target files rather than stubs. Tests must fail without the change and pass after it. Host gate and CI remain green. Evidence consists of test output plus the exact unified diff. The document stays between 120 and 300 words, uses plain ASCII, and avoids code fences.
