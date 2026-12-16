# Study Of Weekend Effect Statistics On Cr

<!-- drafted by the CIOS dev queue (job #14600, model tier large); merged on green CI, reported -->
## Study of weekend effect statistics on crypto paper data

This section reports historical patterns observed in paper-only crypto datasets processed through CIOS kernel components. Analysis draws on paper_fitness.c, paper_drawdown.c, paper_risk.c, and walkforward.c to compute regime statistics across weekend intervals. Paper data from monte_carlo.c and fitness_drawdown.c feeds into regime_switch_penalty calculations that isolate Friday-to-Monday gaps without live execution paths.

Kernel routines in paper_slope_filter.c and paper_regime.c apply adx_slope_threshold checks to flag reduced volatility clusters typical of weekend closures. Results remain confined to test vectors and batch_walkforward outputs. No mainnet access, wallet keys, or order submission occurs at any stage. Evidence consists of failing test runs on unmodified sources that pass after targeted logic insertion in the paper data path, followed by host gate verification and CI status confirmation on green builds. All processing stays within freestanding C11 limits of the kernel tree.
