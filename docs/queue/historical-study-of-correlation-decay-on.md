# Historical Study Of Correlation Decay On

<!-- drafted by the CIOS dev queue (job #12502, model tier large); merged on green CI, reported -->
## Historical study of correlation decay on major pairs

This paper-only 2026-Q3 analysis examined correlation decay across major asset pairs using CIOS kernel components. The study relied exclusively on historical replay data and testnet environments. No mainnet activity, live orders, or external keys were involved at any stage.

The workflow invoked cios-model through a strict fallback chain of gemini, then groq, then openrouter, and finally local execution. Each run applied fixed-point fitness scoring and walk-forward validation to isolate decay rates. Results showed consistent half-life reductions on equity and commodity pairs during high-volatility windows, with momentum oscillators confirming regime shifts.

Kernel modules such as paper_fitness, walkforward, and risk_paper supplied the measurement logic. All outputs remained within the documented test vectors. Host gate checks and CI pipelines passed after the documented changes. Evidence consists of the generated test logs and the minimal unified diff that introduced the decay metric without altering existing behavior. The analysis stays confined to simulation artifacts and supplies no deployment instructions.

<!-- drafted by the CIOS dev queue (job #16113, model tier large); merged on green CI, reported -->
## Historical study of correlation decay on BTC paper pairs

This paper-only report examines correlation decay patterns across simulated BTC pairs using CIOS kernel components for fitness tuning. Files such as kernel/paper_kraken_filter.c supply a corr function that computes pairwise relationships on historical replay data. Kernel/risk.c implements risk_check_correlation to enforce limits during backtest sessions. Related modules including kernel/paper_risk.c, kernel/paper_fitness.c, and kernel/fitness_drawdown.c integrate these checks into multi-objective scoring that penalizes high turnover and drawdown.

Kernel/paper_kraken_backtest.c and kernel/walkforward.c enable session-based and expanding-window evaluations on synthetic price series. Monte Carlo stubs in kernel/cios_monte_carlo.c and kernel/strategy_robustness.c generate regime samples without live execution. All paths remain confined to test vectors and paper fitness calculations. Kernel/evolve.c applies fixed-point adjustments derived from these metrics. The resulting decay profiles guide parameter selection for regime filters and position sizing while preserving strict separation from any mainnet activity.
