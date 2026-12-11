# Paper Kraken Study Of Weekend Gap Statis

<!-- drafted by the CIOS dev queue (job #6922, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of weekend gap statistics 2024-2026

Paper Kraken research examines weekend price gaps across alt pairs using only simulated data feeds. The study covers 2024 through 2026 periods drawn from historical test sets. Kernel modules such as paper_kraken.c and paper_position_manager.c supply the risk and sizing logic. Paper_risk.c and paper_regime.c provide the volatility and regime filters applied before each gap measurement. 

Analysis runs inside the evolve fitness loop to score gap persistence after Friday close and Monday open. Monte carlo routines in cios_monte_carlo.c generate repeated walk-forward samples that isolate gap size distributions. Results feed the multi-objective fitness function in paper_fitness.c so that turnover penalties remain active. All execution stays on testnet or paper accounts with no live orders or external keys. 

Host gate checks confirm CI status before any merge. Test vectors validate that gap statistics change only when the regime filter or risk budget parameters are altered. Output remains limited to logged metrics and summary tables stored in the drive.
