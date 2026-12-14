# Paper Study Of Correlation Breakdown Eve

<!-- drafted by the CIOS dev queue (job #9232, model tier large); merged on green CI, reported -->
## Paper study of correlation breakdown events 2025

This section documents a paper-only historical analysis of correlation breakdown events observed during 2025 market regimes. The study processes synthetic return series through CIOS kernel components to measure shifts in pairwise asset correlations and resulting drawdown amplification. All work remains confined to testnet simulation paths with no external network access or live execution.

The analysis begins by loading pre-generated return vectors into walk_forward_expanding from backtest_walkforward.c. Regime detection then applies paper_regime_adx_threshold and walk_regime stubs to isolate breakdown intervals. Risk metrics are computed via cios_max_drawdown in fitness_drawdown.c and paper_risk_check_corr to quantify correlation spikes against position limits. Monte Carlo robustness checks from monte_carlo_robustness and cios_monte_carlo.c generate repeated trials under varied volatility seeds.

Fallback model routing follows the defined chain of cios-model to gemini, groq, openrouter, and local execution only when prior stages report insufficient coverage. Output consists of tabulated correlation matrices and tail shortfall values stored in journal logs. Acceptance requires the full logic path to execute without stubs, accompanied by failing test cases that pass only after the documented changes, plus green host gate and CI results. Evidence includes captured test output and the precise unified diff applied to kernel sources.

<!-- drafted by the CIOS dev queue (job #11193, model tier large); merged on green CI, reported -->
## Paper study of correlation breakdown events 2024-2026

This section records a historical review of correlation breakdown events from 2024 through 2026. All examination stays inside paper and testnet bounds. No mainnet paths, real wallets, keys, or live orders appear. The workflow routes queries through cios-model with the ordered fallback gemini then groq then openrouter then local. Real logic must exist inside the target file. Tests must fail when the change is absent. Host gate checks plus CI runs must both finish green. Evidence takes the form of captured test output together with the exact diff that produced the result. Kernel modules such as evolve.c, paper_fitness.c, and fitness_drawdown.c supply the fixed-point arithmetic and regime detection routines used for the study. The review isolates patterns in equity curves and maximum drawdown sequences under controlled replay conditions only. Output remains limited to factual statements that fit within the documented word range and plain punctuation rules.
