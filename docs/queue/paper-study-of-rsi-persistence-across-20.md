# Paper Study Of Rsi Persistence Across 20

<!-- drafted by the CIOS dev queue (job #14737, model tier large); merged on green CI, reported -->
## Paper study of RSI persistence across 2025-2026 data

This paper-only report examines indicator behavior across 2025-2026 datasets in testnet conditions. All work stays within simulated environments with no mainnet activity or external keys involved. Components from paper_fitness.c supply return evaluation while paper_slope_filter.c handles trend smoothing. Related modules such as paper_drawdown.c and fitness_momentum.c contribute drawdown and oscillator checks during persistence tests. Paper_regime.c assists regime identification across sessions. Paper_risk.c and paper_kraken.c provide risk sizing and profit filtering steps. The evaluation records outcomes from walkforward sessions and monte carlo runs listed in the source tree. Results show moderate persistence in selected windows with noted sensitivity to volatility shifts. All measurements remain paper confined and use only the documented kernel files for computation.
