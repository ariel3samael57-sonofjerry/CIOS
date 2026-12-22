# Regime Switch Probability Matrix From Pa

<!-- drafted by the CIOS dev queue (job #16350, model tier mid); merged on green CI, reported -->
## Regime switch probability matrix from paper historical labels

This paper-only study builds a regime switch probability matrix using historical labels from backtest data. The matrix supports analysis inside the CIOS kernel for walkforward and regime detection tasks. Sources include regime_switch.c for core logic and paper_regime.c for paper-specific filters that avoid any live execution paths. Related modules such as walk_regime.c and batch_walkforward.c supply the expanding window routines that feed labeled sequences into the matrix calculation.

All processing stays within test vectors and synthetic datasets. No mainnet activity, real orders, or external keys appear at any stage. The implementation draws from existing fitness and monte_carlo stubs to produce transition counts that update the matrix entries. Acceptance requires the matrix logic to execute fully in the target files, with tests that fail before the addition and pass after. Host gate checks plus CI results supply the required evidence through output logs and the applied diff.

The study records transition probabilities across volatility and trend regimes identified in the paper labels. These probabilities integrate with existing drawdown and kelly routines to refine paper position sizing. Output remains confined to console or journal logs inside the freestanding kernel environment.
