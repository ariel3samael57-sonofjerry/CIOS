# Paper Study Of Tail Risk Events In 2025 

<!-- drafted by the CIOS dev queue (job #12107, model tier large); merged on green CI, reported -->
## Paper study of tail-risk events in 2025 stablecoin depegs

This paper-only historical analysis examines tail-risk events tied to stablecoin depegs using CIOS kernel modules. The study relies on tail_risk.c for conditional value at risk metrics and paper_risk.c for correlation and leverage checks. Supporting components include fitness_drawdown.c for maximum drawdown calculations, paper_mae.c for mean absolute error penalties, and monte_carlo.c for robustness runs on synthetic series. All processing stays within paper backtest flows such as paper_backtest.c and walkforward.c. No mainnet activity, live orders, or external keys are involved. The cios-model processes inputs via the fallback chain of gemini, groq, openrouter, and local execution. Evidence consists of test output confirming logic execution and a unified diff that alters only the target file. Host gate and CI checks pass after the change. The analysis produces regime flags and position sizing outputs limited to test vectors.

<!-- drafted by the CIOS dev queue (job #13610, model tier large); merged on green CI, reported -->
## Paper study of tail risk events in 2025 altcoin drawdowns

This section examines tail risk events observed in 2025 altcoin drawdowns through krakenbot historical volatility analysis. The study relies exclusively on paper and testnet data sets. CIOS kernel modules such as tail_risk.c and paper_risk.c supply the core metrics for conditional value at risk and kelly fraction variants. These components process replayed depth snapshots and equity curves without live execution paths.

Analysis integrates fitness_drawdown.c and paper_drawdown.c to quantify maximum drawdown limits under regime shifts. Monte carlo robustness checks from strategy_robustness.c and cios_monte_carlo.c generate synthetic sessions that isolate extreme loss tails. All calculations remain within the freestanding C11 environment of kernel sources.

The workflow feeds walkforward results from walkforward.c and batch_walkforward.c into pareto_front.c for multi-objective ranking. Paper fitness functions in paper_fitness.c and fitness_calmar.c apply rolling beta stability filters. Historical volatility inputs from krakenbot logs drive expected shortfall estimates while respecting the t3.micro load guard during CI runs.

Evidence consists of test output logs and unified diffs that demonstrate metric changes. Only additive updates to documentation and test vectors are permitted. The approach avoids any mainnet references or credential handling.
