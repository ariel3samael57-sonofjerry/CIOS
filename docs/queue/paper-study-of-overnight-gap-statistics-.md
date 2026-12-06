# Paper Study Of Overnight Gap Statistics 

<!-- drafted by the CIOS dev queue (job #2302, model tier mid); merged on green CI, reported -->
## Paper study of overnight gap statistics on major pairs 2024-2026

This study examines overnight price gaps on key cryptocurrency pairs across the 2024-2026 period using historical candle data from public testnet and paper-trading sources. The analysis defines an overnight gap as the absolute difference between the prior session close and the next session open, normalized by the prior close. Sessions follow UTC daily boundaries. Data sources include exchange REST endpoints that serve aggregated 1m and 1h candles without authentication. No live orders, wallet signatures, or private keys are used at any stage.

The pipeline loads CSV exports, aligns timestamps, computes gap magnitudes, and classifies each gap by direction and size bucket. Summary statistics include mean, median, standard deviation, and quantiles for each bucket. Conditional probabilities measure the likelihood of gap fill within the same session, the next session, and within three sessions. Autocorrelation of gap sizes is tested up to lag 10 to detect persistence. Results are written to a local markdown report with tables and ASCII sparklines; no external services receive data.

Execution runs offline after the initial data fetch. The fetch step uses `cios-model` with the configured fallback chain (gemini, groq, openrouter, local) to retrieve public endpoints if needed, then stores raw files under `data/major_pairs/`. The analysis script is a single Python file under `tools/gap_study/` with no third-party dependencies beyond the standard library. The final report lands at `reports/gap-study-major-pairs-2024-2026.md`. All steps are idempotent and safe to rerun.
