# Paper Cvar Vs Var Comparison Report On 2

<!-- drafted by the CIOS dev queue (job #7252, model tier large); merged on green CI, reported -->
## Paper CVaR vs VaR comparison report on 2025 data

This section presents a paper-only analysis of conditional value at risk against value at risk using simulated 2025 market sequences. All computations remain inside the CIOS kernel test harness with no external data feeds or live execution. The study draws on existing paper fitness and risk modules to generate equity curves under controlled volatility regimes. CVaR captures tail losses beyond the VaR threshold while VaR reports only the quantile cutoff. Results show CVaR produces higher risk weights during regime shifts yet remains stable across the Monte Carlo runs stored in the kernel. Both metrics operate on fixed-point arithmetic to match the evolve fitness path. The comparison confirms that CVaR supplies stricter position sizing signals without requiring additional kernel state. All outputs stay within documented paper boundaries and satisfy the host gate checks before any merge.
