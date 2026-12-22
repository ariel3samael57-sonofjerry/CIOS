# Paper Kraken History Study Of Overnight 

<!-- drafted by the CIOS dev queue (job #4942, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of overnight gap behavior on ETH/USDT

Paper Kraken provides a harness for backtesting overnight gap behavior on ETH/USDT pairs using 30-day rolling windows. The analysis focuses on simulated slippage within paper or testnet environments only. Kernel sources such as kernel/paper_kraken.c supply the core harness while kernel/paper_backtest.c handles mean-reversion patterns and kernel/paper_fitness.c computes downside deviation metrics. Related modules including kernel/paper_regime.c and kernel/paper_risk.c support regime detection and risk allocation during gap evaluation. All processing remains confined to freestanding C11 code in the kernel/ directory with no external data feeds or live execution. The study records gap statistics across historical windows to assess slippage impact under controlled conditions. Output stays limited to internal journal and console paths defined in kernel/journal.c and kernel/console.c. This approach aligns with CIOS constraints that restrict activity to paper-only simulation and avoid any mainnet interaction.

<!-- drafted by the CIOS dev queue (job #13177, model tier mid); merged on green CI, reported -->
## Paper Kraken: History study of overnight gap patterns on major pairs

This paper-only analysis examines overnight gap patterns on major cryptocurrency pairs using historical data from 2024-2026. The study adheres to CIOS constraints, executing entirely within paper or testnet environments. No mainnet interactions, real wallets, or keys are used. The cios-model employs a fallback chain starting with Gemini, then Groq, followed by OpenRouter, and finally local execution if necessary. Acceptance criteria include real logic implementation in the target, failing tests without the change, and approval from the host gate and CI pipeline. Outputs are recorded internally and do not involve any external systems.
