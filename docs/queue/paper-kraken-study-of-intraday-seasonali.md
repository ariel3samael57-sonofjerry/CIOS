# Paper Kraken Study Of Intraday Seasonali

<!-- drafted by the CIOS dev queue (job #8406, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of intraday seasonality on futures proxies

This paper-only historical report examines intraday seasonality patterns on futures proxies using CIOS kernel components. Analysis relies on walk_forward_stability from kernel/paper_kraken.c and supporting routines in kernel/paper_regime.c plus kernel/paper_backtest.c. All processing stays within test vectors and simulated data sets. No mainnet access, live orders, or external keys are involved at any stage.

The study applies fixed-point fitness calculations from kernel/evolve.c to measure seasonal edge stability across rolling windows. Monte Carlo robustness checks from kernel/strategy_robustness.c and kernel/cios_monte_carlo.c validate results against synthetic regimes. Output remains confined to paper metrics such as profit factor, maximum drawdown, and regime classification.

Development followed documented CIOS lessons: changes target real logic in the paper Kraken path, tests must fail without the update, and host gate plus CI must pass before acceptance. Evidence consists of test output logs and the precise unified diff that introduces the seasonality detector. The report uses the cios-model fallback chain only for generation and stays under the t3.micro load guard. All artifacts are additive and limited to documentation and paper test vectors.
