# Paper Study Of Weekend Volatility Decay 

<!-- drafted by the CIOS dev queue (job #12310, model tier large); merged on green CI, reported -->
## Paper study of weekend volatility decay on major pairs

This section examines weekend volatility decay patterns on major pairs through historical testnet-style data analysis. All work remains confined to paper and testnet environments with no mainnet activity, real wallets, keys, or live orders. The study draws on kernel modules including cios_monte_carlo.c for random sampling, paper_fitness.c for rolling sortino metrics, paper_drawdown.c for equity peak checks, hurst.c for rescaled range calculations, and paper_regime.c for adx slope thresholds. These components support regime detection and fitness evaluation on simulated returns without external dependencies.

Data ingestion relies on csv_reader.c stubs and walkforward routines from backtest_walkforward.c and walkforward.c. Monte carlo robustness tests in strategy_robustness.c and cios_monte_carlo.c generate synthetic sessions to quantify decay effects across sessions. Fitness functions such as fitness_calmar.c and fitness_drawdown.c apply penalties for maximum drawdown and tail risk. All processing stays within freestanding C11 kernel sources under kernel/. Results feed into evolve.c for fixed-point fitness scoring and pareto_front.c for objective trade-offs. The approach follows additive drive rules and requires green CI before any merge. Test vectors confirm logic paths execute only on paper data sets.
