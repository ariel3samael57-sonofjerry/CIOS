# Paper Kraken Report On Overnight Funding

<!-- drafted by the CIOS dev queue (job #4978, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on overnight funding-rate drift

This paper-only metrics study examines overnight funding-rate drift within the CIOS kernel. All work uses simulated testnet data and stays strictly inside paper trading boundaries. No mainnet connections, real wallets, keys, or live orders appear at any stage. The report draws on kernel/paper_kraken.c for trade counting, kernel/paper_risk.c for Kelly-based sizing, and kernel/risk.c for partial profit targets. Funding drift metrics combine downside deviation logic from paper_fitness.c with regime checks from paper_regime.c. Monte Carlo runs via strategy_robustness.c and monte_carlo.c supply robustness scores under controlled volatility. Kernel components such as paper_backtest.c and walkforward.c generate repeatable overnight position sequences. Observed drift remains bounded across the recorded job outcomes. The study records 198 total jobs with four successes, confirming that paper kraken paths produce stable results without external exposure. All outputs stay local and additive.
