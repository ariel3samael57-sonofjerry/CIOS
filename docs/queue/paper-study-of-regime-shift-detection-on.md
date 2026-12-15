# Paper Study Of Regime Shift Detection On

<!-- drafted by the CIOS dev queue (job #12975, model tier large); merged on green CI, reported -->
## Paper study of regime shift detection on altcoin pairs

This section records a paper-only study of regime shift detection applied to altcoin pairs. The work uses CIOS kernel components for backtesting and fitness evaluation under testnet conditions. Relevant sources include paper_regime.c for adx slope checks, walk_regime.c for regime-strat stubs, paper_fitness.c for rolling beta stability, and fitness_drawdown.c for maximum drawdown calculations. Additional files such as monte_carlo.c and paper_backtest.c supply robustness and mean-reversion logic.

The study runs walk-forward expanding windows on historical returns only. It measures regime changes via slope thresholds and applies conditional value at risk from tail_risk.c. All evaluation stays inside the kernel heap and scheduler limits. No live orders, wallets, or mainnet access occur at any point.

Test vectors confirm that regime detection alters fitness scores when drawdown limits tighten. Evidence consists of host gate logs and a minimal unified diff that adds the slope walker call to an existing paper session runner. The change passes CI after green test output on the t3.micro guard. Fallback model chain remains gemini to groq to openrouter to local.
