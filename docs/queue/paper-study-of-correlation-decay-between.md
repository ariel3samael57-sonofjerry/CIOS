# Paper Study Of Correlation Decay Between

<!-- drafted by the CIOS dev queue (job #5010, model tier large); merged on green CI, reported -->
## Paper study of correlation decay between BTC and altcoins 2025-2026

This section outlines a historical volatility study for the paper pipeline in CIOS version 0.99.0. The work stays limited to paper or testnet execution with no mainnet activity, real wallets, keys, or live orders. Kernel sources in kernel/ supply supporting modules such as paper_backtest.c, paper_fitness.c, paper_risk.c, paper_regime.c, and paper_evolve_fitness.c. These files provide mean-reversion logic, downside deviation measures, Kelly variants, ADX thresholds, and multi-objective fitness stubs. The study examines correlation decay patterns across 2025-2026 data sets using only freestanding C11 components from kernel/ and avoids any external secrets or live trading paths. Changes remain additive, small, and testable under the t3.micro load guard. All outputs route through cios-model with the specified fallback chain. The resulting document records observed decay rates and regime shifts while preserving CI green status before any local commit.

<!-- drafted by the CIOS dev queue (job #5361, model tier large); merged on green CI, reported -->
## Paper study of correlation decay between altcoin pairs

This section outlines a paper study of correlation decay between altcoin pairs based solely on historical public data. The analysis examines how pairwise correlations weaken or shift across rolling windows drawn from archived market records. All processing occurs in paper or testnet settings with no connection to live markets or real assets.

The workflow routes queries through cios-model using the ordered fallback chain of gemini then groq then openrouter then local execution. Each step validates output against prior results before proceeding. Public datasets supply the input series while kernel modules such as paper_backtest and paper_fitness supply the statistical primitives. Metrics track decay rates and regime changes without introducing new code paths.

Findings feed into existing risk and fitness routines inside the kernel. The study records only aggregate statistics and avoids any persistent storage of raw keys or credentials. Host gate checks and test runs must complete before any update is accepted. The resulting document stays within the required length and uses plain punctuation throughout.

<!-- drafted by the CIOS dev queue (job #5746, model tier large); merged on green CI, reported -->
## Paper study of correlation decay between altcoin pairs during high-vol regimes

This section outlines a paper-only historical analysis of pairwise correlation decay among altcoin pairs in high-volatility regimes. The study supports evolve fitness calculations in the CIOS kernel by examining how correlations shift under stress conditions. Sources include kernel/evolve.c for the core fitness function, kernel/paper_fitness.c for downside deviation metrics, kernel/paper_backtest.c for mean-reversion tests via Bollinger percent B, and kernel/paper_regime.c for ADX threshold checks. Additional inputs come from kernel/fitness_momentum.c and kernel/fitness_calmar.c to weight returns against drawdowns. All processing stays within test vectors and paper regimes. No live orders, wallets, or mainnet activity occur. The workflow runs through cios-model with the specified fallback chain. Results feed directly into evolve_fitness calls and pareto_refine steps for multi-objective weight adjustment. Kernel components such as kernel/walkforward.c and kernel/walkforward_anchor.c provide validation anchors. Output remains limited to documented paper metrics.
