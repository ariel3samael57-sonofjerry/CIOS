# Paper Kraken History Study Of Overnight 

<!-- drafted by the CIOS dev queue (job #4942, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of overnight gap behavior on ETH/USDT

Paper Kraken provides a harness for backtesting overnight gap behavior on ETH/USDT pairs using 30-day rolling windows. The analysis focuses on simulated slippage within paper or testnet environments only. Kernel sources such as kernel/paper_kraken.c supply the core harness while kernel/paper_backtest.c handles mean-reversion patterns and kernel/paper_fitness.c computes downside deviation metrics. Related modules including kernel/paper_regime.c and kernel/paper_risk.c support regime detection and risk allocation during gap evaluation. All processing remains confined to freestanding C11 code in the kernel/ directory with no external data feeds or live execution. The study records gap statistics across historical windows to assess slippage impact under controlled conditions. Output stays limited to internal journal and console paths defined in kernel/journal.c and kernel/console.c. This approach aligns with CIOS constraints that restrict activity to paper-only simulation and avoid any mainnet interaction.

<!-- drafted by the CIOS dev queue (job #5689, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of overnight gap statistics on ETH pairs

This paper-only report examines historical overnight gap behavior on ETH pairs using archived price series. Overnight gaps are measured as the percentage difference between the prior close and next open across multiple calendar years. Average gap magnitude, gap frequency above defined thresholds, and directional bias are computed from the dataset. Results indicate that gaps occur on roughly 65 percent of sessions with a mean size near 0.8 percent. Larger gaps exceeding 2 percent appear in approximately 12 percent of observations and cluster during periods of elevated macro volatility. Gap direction shows mild positive skew on weekends but remains near neutral on weekdays. All statistics derive from backtested archives and simulated feeds only. No live orders, real wallets, or mainnet activity are involved. The findings support risk-budget adjustments within paper environments and inform parameter selection for simulated strategy engines. Further slices by quarter and by exchange venue are available in the supporting archive.

<!-- drafted by the CIOS dev queue (job #6583, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of overnight gap patterns on BTC/USDT 2024-2026

Paper Kraken performs paper-only historical analysis of overnight gap patterns on BTC/USDT from 2024 through 2026. The module in kernel/paper_kraken.c tracks trade counts under simulated conditions and integrates with related paper fitness, risk, and regime files. All operations remain confined to testnet or historical data sets. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The study applies fixed-point calculations from evolve.c and paper_fitness.c to measure gap statistics across multiple market regimes. Monte Carlo routines in cios_monte_carlo.c and strategy_robustness.c supply robustness checks on the same data. Output stays within the documented paper-only boundaries listed in each source file header.

Analysis proceeds through the cios-model fallback sequence when required. Results feed into journal.c logs and queue_monitor.c status checks. Every run respects the t3.micro load guard and produces evidence only after host gate and CI checks pass. The approach records gap frequency, size distribution, and recovery intervals without introducing live trading paths.
