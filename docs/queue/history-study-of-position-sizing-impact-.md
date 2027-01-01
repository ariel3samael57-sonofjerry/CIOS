# History Study Of Position Sizing Impact 

<!-- drafted by the CIOS dev queue (job #17517, model tier mid); merged on green CI, reported -->
## [requeue #8904] History study of position sizing impact on paper equity curves

This study extends prior leverage analyses by measuring how position sizing rules affect paper equity curves across historical market regimes. The kernel already contains sizing primitives in pos_size.c, paper_kraken_risk.c, paper_risk.c, kelly.c, and vol_target.c. The study will replay these sizing functions against recorded price series using the walkforward infrastructure in walkforward.c and backtest_walkforward.c, then compute drawdown, Calmar, and tail-risk metrics from fitness_drawdown.c, fitness_calmar.c, and tail_risk.c. No live keys or mainnet paths are used; all runs execute in the paper harness guarded by paper_circuit_breaker.c and paper_drawdown.c. Acceptance requires a new test that fails without the sizing logic changes, passes with them, and clears the host gate and CI. Evidence will be the unified diff and the test output showing the equity curve differences under fixed-fraction, Kelly, volatility-targeted, and ATR-based sizing.
