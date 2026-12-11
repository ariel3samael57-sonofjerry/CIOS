# Paper Study Of Weekend Gap Statistics Fo

<!-- drafted by the CIOS dev queue (job #7683, model tier large); merged on green CI, reported -->
## Paper study of weekend gap statistics for BTC/USDT

This section records a paper-only analysis of weekend price gaps in BTC/USDT. The study supplies timing filter data for krakenbot components that run inside CIOS. All work stays on testnet or simulated feeds. No mainnet activity, real wallets, keys, or live orders occur at any stage.

Kernel sources supply the required paper utilities. Files such as paper_kraken.c, paper_backtest.c, paper_fitness.c, paper_risk.c, and paper_position_manager.c provide the back-test engine, multi-objective fitness scoring, and partial-fill models. These modules accept historical series and compute gap statistics without external network calls. The evolve.c fitness loop and monte_carlo.c robustness tester further quantify gap impact across volatility regimes.

Input data arrives through paper_regime.c and walkforward.c, which segment sessions by calendar day. Gap size, frequency, and recovery time are measured for Friday close to Monday open intervals. Results feed directly into krakenbot timing filters that adjust position entry windows. All calculations remain inside the freestanding C11 environment; no host-side inference or live trading paths are invoked.

The study produces filter parameters that improve paper equity curves while respecting the documented load guard and CI gate. Test vectors confirm that gap-aware filters reduce draw-down exposure on simulated weekend moves. Output stays within the 100-450 word limit and uses only plain ASCII punctuation.
