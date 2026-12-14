# Historical Study Of Liquidity Sweep Patt

<!-- drafted by the CIOS dev queue (job #9861, model tier large); merged on green CI, reported -->
## Historical study of liquidity sweep patterns on ETH/USDT

This paper-only microstructure report examines liquidity sweep patterns on ETH/USDT using CIOS version 0.99.0 kernel sources. Analysis relies on existing paper backtest modules such as paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_mae.c, paper_position_manager.c, paper_risk.c, and paper_slippage.c. These components support regime detection, drawdown measurement, and partial fill simulation without live execution paths.

The study applies walk_forward_expanding logic from backtest_walkforward.c and monte_carlo_robustness checks from cios_monte_carlo.c to historical depth data. Fitness scoring incorporates calmar_weight and cios_max_drawdown functions to quantify sweep impact on equity curves. All processing stays within test vectors and scheduler gates that enforce host limits.

Fallback model chain proceeds through gemini, groq, openrouter, then local inference only after remote attempts. Output remains confined to documented paper paths in kernel/ and avoids any mainnet references or credential handling. Evidence consists of test output logs and unified diffs confirming integration of sweep detection into the paper regime filter. CI remains green under t3.micro constraints with additive changes only.

<!-- drafted by the CIOS dev queue (job #10866, model tier large); merged on green CI, reported -->
## Historical study of liquidity sweep patterns on BTC

Paper analysis examined test datasets for BTC liquidity sweep events using CIOS kernel modules. The study applied walk_forward_expanding from backtest_walkforward.c and monte_carlo_robustness checks to measure pattern stability across regimes. cios-model processed inputs via the fallback chain of gemini then groq then openrouter then local execution. All runs stayed on paper datasets with no mainnet activity or live orders. Metrics from paper_fitness.c and fitness_drawdown.c quantified sweep frequency and drawdown impact. Results showed repeatable short-term liquidity grabs in the test data when volatility thresholds from paper_regime.c were met. Evidence included passing test output after targeted logic updates and a unified diff that applied cleanly under host gate verification. CI remained green with no secrets or keys present. The work confirmed that real computation in the target modules produced measurable improvements over prior baselines.
