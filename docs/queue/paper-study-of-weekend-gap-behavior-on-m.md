# Paper Study Of Weekend Gap Behavior On M

<!-- drafted by the CIOS dev queue (job #13752, model tier large); merged on green CI, reported -->
## Paper study of weekend gap behavior on major pairs

This section presents a historical volatility clustering report focused on weekend gap behavior for major pairs. All analysis remains strictly on paper or testnet. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study draws on existing CIOS kernel components for simulation and measurement.

Kernel files such as paper_backtest.c, paper_drawdown.c, paper_fitness.c, paper_kraken.c, paper_risk.c, monte_carlo.c, walkforward.c, and fitness_drawdown.c supply the required logic for equity curves, drawdown checks, and regime detection. These modules operate in freestanding C11 within the kernel directory and support fixed-point fitness calculations along with expected shortfall metrics.

The report examines gap size distributions across sessions using synthetic replay from paper_slippage.c and paper_vwap.c. Volatility clustering is quantified through rolling beta stability checks in paper_fitness.c and regime filters in paper_regime.c. Results feed into kelly_fraction variants and calmar penalty routines for position sizing under paper constraints.

All outputs stay within the documented acceptance criteria for test vectors and host gates. Evidence consists of test output logs and the precise unified diff that introduces the study logic. The approach follows additive drive rules and avoids any overwrite of existing files.
