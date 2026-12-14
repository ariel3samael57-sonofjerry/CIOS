# Generate Equity Curve Statistics For Pap

<!-- drafted by the CIOS dev queue (job #10099, model tier large); merged on green CI, reported -->
## Generate equity curve statistics for paper mean-reversion variants

This section documents the process for producing equity curve statistics on paper mean-reversion variants inside CIOS version 0.99.0. All work remains strictly paper or testnet. No mainnet activity, real wallets, keys, or live orders occur at any stage. The implementation draws on existing kernel sources such as paper_mean_reversion.c, paper_fitness.c, paper_mae.c, and fitness_drawdown.c to compute metrics including maximum drawdown, mean absolute error, and regime-adjusted returns.

Report generation begins by calling cios-model with the required fallback chain of gemini, then groq, then openrouter, then local. The resulting logic must contain executable functions rather than stubs or comments. Tests are written so they fail before the change and pass after it. The host gate runs first, followed by full CI. Only when both pass and evidence consists of test output plus the applied unified diff does the task count as complete.

The document stays within the 120-300 word range and uses only plain ASCII. Changes follow additive drive rules and avoid any deletion of prior files. This produces a minimal, verifiable report that integrates directly with the kernel's paper-only backtest and fitness modules.
