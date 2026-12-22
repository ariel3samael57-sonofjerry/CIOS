# Paper Study Of Intraday Momentum Decay O

<!-- drafted by the CIOS dev queue (job #16482, model tier mid); merged on green CI, reported -->
## Paper study of intraday momentum decay on kraken pairs

This section documents a historical volatility study of intraday momentum decay restricted to Kraken pairs using only paper or testnet data. The work draws on existing kernel modules including paper_kraken.c for multi-timeframe backtests, paper_kraken_backtest.c for session filters, paper_slope_filter.c for price series analysis, and fitness_momentum.c for oscillator computation. Additional support comes from regime_switch.c, walkforward.c, and paper_risk.c to evaluate decay under varying conditions without live execution.

All processing stays within freestanding C11 sources under kernel/. The study applies fixed-point arithmetic from evolve.c and fixed_sqrt.c to maintain deterministic results on t3.micro hardware. Acceptance requires real logic changes verified by tests that fail before the update, followed by host gate checks and green CI. Evidence consists of captured test output and the corresponding unified diff. The approach follows the documented fallback chain for cios-model calls and limits output to plain factual description in the 120-300 word range.
