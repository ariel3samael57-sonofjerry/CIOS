# Paper Kraken Generate Summary Report Of 

<!-- drafted by the CIOS dev queue (job #10924, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate summary report of 2026-Q4 backtest metrics

Paper Kraken aggregates 2026-Q4 backtest metrics from kernel sources such as paper_fitness.c, paper_mae.c, fitness_drawdown.c and evolve.c. The process stays strictly paper or testnet. No mainnet access, wallets, keys or live orders occur at any stage.

Cios-model drives report generation with an explicit fallback chain of gemini, groq, openrouter and local. Each step produces plain text summaries of profit factor, maximum drawdown, Calmar ratio and regime stability. Output files land only in designated Drive locations under additive rules.

Real logic resides in the target module. Tests exercise the aggregation path and fail without the implementation. Host gate checks plus CI must both pass before any merge. Evidence consists of captured test output together with the exact unified diff that introduced the change. All steps respect the t3.micro load guard and avoid redundant calls.
