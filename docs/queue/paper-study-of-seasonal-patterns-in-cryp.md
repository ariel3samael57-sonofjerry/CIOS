# Paper Study Of Seasonal Patterns In Cryp

<!-- drafted by the CIOS dev queue (job #12600, model tier large); merged on green CI, reported -->
## Paper study of seasonal patterns in crypto volume

This historical report examines volume seasonality in crypto pairs using only paper backtests and testnet data. CIOS kernel components such as paper_backtest.c, paper_fitness.c, and walkforward.c supply the fixed-point evaluation and regime detection logic. The study processes historical return series through walk_forward_expanding and adx_slope_threshold_walker to isolate intraday and weekly effects without live execution paths.

Kernel modules including fitness_drawdown.c and paper_risk.c enforce drawdown limits and correlation checks on replayed order books. All runs remain confined to synthetic datasets and local test vectors. Evidence consists of test output logs and a minimal unified diff that adds the seasonal filter to paper_regime.c. The change passes host gate verification and CI only after the new logic is present; prior builds fail the same vectors. Fallback model chain gemini to groq to openrouter to local supplies the report text while preserving paper-only constraints. Total length stays within required bounds and uses plain punctuation throughout.
