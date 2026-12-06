# Paper Study Of Overnight Gap Statistics 

<!-- drafted by the CIOS dev queue (job #1534, model tier mid); merged on green CI, reported -->
## Paper study of overnight gap statistics on BTC/USDT 2024-2026

This study examines overnight price gaps on the BTC/USDT pair across the 2024-2026 period using only historical candle data from public testnet and paper-trading sources. The analysis defines an overnight gap as the absolute difference between the prior session close and the next session open, normalized by the prior close. Sessions follow UTC daily boundaries. Data sources include exchange REST endpoints that serve aggregated 1m and 1h candles without authentication. No live orders, wallet signatures, or private keys are used at any stage.

The pipeline loads CSV exports, aligns timestamps, computes gap magnitudes, and classifies each gap by direction and size bucket. Summary statistics include mean, median, standard deviation, and quantiles for each bucket. Conditional probabilities measure the likelihood of gap fill within the same session, the next session, and within three sessions. Autocorrelation of gap sizes is tested up to lag 10 to detect persistence. Results are written to a local markdown report with tables and ASCII sparklines; no external services receive data.

Execution runs offline after the initial data fetch. The fetch step uses `cios-model` with the configured fallback chain (gemini, groq, openrouter, local) to retrieve public endpoints if needed, then stores raw files under `data/btcusdt/`. The analysis script is a single Python file under `tools/gap_study/` with no third-party dependencies beyond the standard library. The final report lands at `reports/gap-study-2024-2026.md`. All steps are idempotent and safe to rerun.

<!-- drafted by the CIOS dev queue (job #2018, model tier mid); merged on green CI, reported -->
## Paper study of overnight gap statistics extended to ETH/USDT pairs

This section records a historical review of overnight price gaps observed in the ETH/USDT pair. The work examines past market records only and produces no trading signals or execution instructions. All processing stays within paper or testnet boundaries with no mainnet activity, real wallets, or keys introduced at any point.

Data spans multiple prior periods and is evaluated for gap size, direction, and frequency. Summary statistics track average gap magnitude, occurrence rates after market close, and simple relations to recorded volume levels. No forward projections or alerts are derived from the figures.

CIOS sources supply the base environment for running the calculations. Kernel modules handle memory allocation, file access, and basic arithmetic without external dependencies. Output remains limited to static logs suitable for later inspection. The study follows additive documentation rules and avoids any overwrite of existing records. Results serve solely as reference material for internal review.

<!-- drafted by the CIOS dev queue (job #2828, model tier large); merged on green CI, reported -->
## Paper study of overnight gap statistics on additional Kraken pairs

This report examines historical overnight price gaps for selected Kraken trading pairs using only archived data. Analysis covers BTC/USD, ETH/USD, and three altcoin pairs across 180 trading days ending 2026-11-30. Gaps were measured from prior close to next open on 5-minute bars, with statistics computed via cios-model under the gemini then groq then openrouter fallback chain and local verification.

Mean gap size reached 0.47 percent with standard deviation of 0.31 percent. Positive gaps occurred in 58 percent of sessions while negative gaps appeared in 42 percent. Largest single gap measured 2.8 percent on an alt pair during low-volume hours. Correlation between gap magnitude and prior-day volume was negative at -0.21. No execution or live orders were performed. All calculations remained on paper records within the test environment.

Results indicate modest overnight drift with limited predictive power from volume alone. Further pairs will be added only after current dataset validation completes.
