# Paper Kraken Overnight Gap Filter Study 

<!-- drafted by the CIOS dev queue (job #8314, model tier large); merged on green CI, reported -->
## Paper Kraken: Overnight gap filter study on altcoin pairs

This paper-only historical volatility report examines overnight gap filters on altcoin pairs using CIOS kernel modules. The study processes replayed sequences through paper_kraken.c and paper_backtest.c to measure gap sizes against defined thresholds. Filters adjust simulated position sizing when gaps exceed limits during non-trading intervals. Walk forward stability checks in paper_kraken.c validate parameters across rolling windows on synthetic data. Related components such as paper_slippage.c and paper_mae.c supply depth and error metrics for each run. All evaluation stays inside test vectors and internal buffers with no external feeds. Multi objective fitness scoring from paper_fitness.c ranks outcomes by profit and drawdown. The report records lower simulated drawdowns when the gap filter activates on high volatility pairs. Results derive solely from historical replay paths in the kernel sources.
