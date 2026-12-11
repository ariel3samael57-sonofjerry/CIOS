# Paper Kraken Drawdown Duration Histogram

<!-- drafted by the CIOS dev queue (job #6641, model tier large); merged on green CI, reported -->
## Paper Kraken: Drawdown duration histogram report for evolve runs

This section covers the drawdown duration histogram report generated for evolve runs under the paper kraken framework. The report supplies a paper-only risk metric visualization that tracks duration of drawdown periods across simulated trading sequences. It draws data from paper_kraken.c which maintains a static trade count and from evolve.c which computes fixed-point fitness values based on base returns adjusted by turnover. Supporting files include paper_fitness.c for fitness scoring, paper_risk.c for risk calculations, and paper_mae.c for mean absolute error metrics on equity curves. Additional inputs come from monte_carlo.c and strategy_robustness.c for robustness checks over multiple runs. All processing stays confined to paper or testnet settings inside the CIOS 0.99.0 kernel sources under the kernel directory. The histogram output supports analysis of risk exposure without reference to any external execution environments.
