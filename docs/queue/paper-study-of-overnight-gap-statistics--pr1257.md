# Paper Study Of Overnight Gap Statistics 

<!-- drafted by the CIOS dev queue (job #1534, model tier mid); merged on green CI, reported -->
## Paper study of overnight gap statistics on BTC/USDT 2024-2026

This study examines overnight price gaps on the BTC/USDT pair across the 2024-2026 period using only historical candle data from public testnet and paper-trading sources. The analysis defines an overnight gap as the absolute difference between the prior session close and the next session open, normalized by the prior close. Sessions follow UTC daily boundaries. Data sources include exchange REST endpoints that serve aggregated 1m and 1h candles without authentication. No live orders, wallet signatures, or private keys are used at any stage.

The pipeline loads CSV exports, aligns timestamps, computes gap magnitudes, and classifies each gap by direction and size bucket. Summary statistics include mean, median, standard deviation, and quantiles for each bucket. Conditional probabilities measure the likelihood of gap fill within the same session, the next session, and within three sessions. Autocorrelation of gap sizes is tested up to lag 10 to detect persistence. Results are written to a local markdown report with tables and ASCII sparklines; no external services receive data.

Execution runs offline after the initial data fetch. The fetch step uses `cios-model` with the configured fallback chain (gemini, groq, openrouter, local) to retrieve public endpoints if needed, then stores raw files under `data/btcusdt/`. The analysis script is a single Python file under `tools/gap_study/` with no third-party dependencies beyond the standard library. The final report lands at `reports/gap-study-2024-2026.md`. All steps are idempotent and safe to rerun.

<!-- drafted by the CIOS dev queue (job #2190, model tier mid); merged on green CI, reported -->
## Paper study of overnight gap statistics on Kraken pairs

This document outlines a paper-based examination of overnight gap statistics across selected Kraken trading pairs. The work centers on historical volatility clustering patterns drawn from test data sets only. All processing stays within simulated environments. No mainnet access, live orders, or real asset movements occur.

The study sequence begins with cios-model and applies the specified fallback chain of gemini, groq, openrouter, and local execution when required. Kernel utilities from the CIOS source tree handle data parsing and basic statistical aggregation. Emphasis rests on measurable gap size, duration, and clustering frequency without introducing external dependencies.

Analysis proceeds through incremental review of archived price series. Each step records observed clusters and their relation to prior session ranges. Output remains limited to factual summaries suitable for later model updates. Remote model selection takes precedence to maintain consistency across runs. The resulting notes support continued refinement under strict test constraints.
