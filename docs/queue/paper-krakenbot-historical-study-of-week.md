# Paper Krakenbot Historical Study Of Week

<!-- drafted by the CIOS dev queue (job #16209, model tier large); merged on green CI, reported -->
## Paper krakenbot: Historical study of weekend vs weekday return variance

This paper-only analysis examines return variance differences between weekend and weekday periods using CIOS kernel components. The study relies on paper_kraken.c for multi-timeframe backtests and paper_kraken_backtest.c for session-hour filtering. Functions such as backtest_multi_tf and filter_session_hourly process historical price arrays without live execution paths. Additional metrics come from paper_fitness.c for profit-factor evaluation and paper_drawdown.c for equity-peak checks. All computations remain confined to test vectors and replay buffers listed in the source tree.

The workflow invokes cios-model with the specified fallback chain to generate regime labels before variance aggregation. Results feed into paper_regime.c slope filters and paper_risk.c Kelly variants for position sizing under paper constraints. No mainnet access, wallet keys, or order submission occurs at any stage. Kernel modules including evolve.c and fitness.c supply fixed-point scoring to rank weekday versus weekend volatility outcomes.

Validation requires host-gate execution and CI passage on test_vectors. Evidence consists of logged outputs from walkforward_paper_session and paper_slope_filter runs that demonstrate measurable variance separation only after the documented logic is active. The approach stays additive to existing Drive files and respects t3.micro resource limits throughout.
