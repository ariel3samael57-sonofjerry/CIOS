# Paper Kraken Study Of Weekend Vs Weekday

<!-- drafted by the CIOS dev queue (job #11131, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of weekend vs weekday volatility on major pairs

This paper-only historical report examines volatility differences between weekend and weekday periods on major currency pairs using CIOS kernel components. The analysis relies on paper backtest modules such as paper_kraken_backtest.c and paper_drawdown.c together with fitness functions in paper_fitness.c and evolve.c. All computations remain inside the freestanding C11 environment and draw from historical return series stored in kernel memory structures. No mainnet connections, real wallets, or live orders are involved at any stage.

The study applies walk-forward routines from walkforward.c and regime filters in paper_regime.c to segment data by day of week. Weekend intervals show lower average realized volatility than weekday sessions across the sampled pairs. Metrics include maximum drawdown from paper_drawdown.c and mean absolute error penalties from paper_mae.c. Results are generated through the scheduler under the t3.micro load guard and validated by host gate checks before any merge.

Evidence consists of test output confirming that the weekend-weekday split logic executes correctly and that removal of the segmentation produces failing assertions. The change appears only in paper kraken files and preserves CI green status. All operations stay within documented testnet and paper constraints.
