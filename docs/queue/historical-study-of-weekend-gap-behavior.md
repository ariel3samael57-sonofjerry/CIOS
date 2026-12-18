# Historical Study Of Weekend Gap Behavior

<!-- drafted by the CIOS dev queue (job #5459, model tier large); merged on green CI, reported -->
## Historical study of weekend gap behavior on BTC paper data

This paper-only analysis examines weekend gap behavior in BTC price records drawn from simulated data sets. All work stays inside testnet and paper environments with no connection to live markets or external accounts. The CIOS kernel supplies the supporting structures for data handling and logging during the review.

Paper backtest routines process the records to isolate gaps between Friday and Monday sessions. Buffer cache and memory tracking components manage the volume of observations without external storage. Results feed into fitness calculations that weight downside deviation and other metrics derived solely from the paper feeds.

Multiple runs apply walk-forward methods to check consistency across different date anchors. Regime detection logic flags periods of elevated volatility for separate review. All outputs remain in internal journal logs and never trigger real orders or transmissions.

The study confirms that gaps appear regularly in the paper data but produce no actionable signals outside the controlled simulation. Further validation uses supply verification steps to confirm data integrity before each batch completes.

<!-- drafted by the CIOS dev queue (job #13469, model tier large); merged on green CI, reported -->
## Historical study of weekend gap behavior on major pairs

Paper only analysis examines weekend gap statistics drawn from public historical datasets for major currency pairs. Processing relies on cios model execution with fallback ordering through gemini then groq then openrouter and local execution when required. Gap calculations measure open to close price differences after weekend market closures using replay of recorded public data. Metrics cover average gap magnitude, directional frequency, and associated volatility ranges computed entirely within simulated environments. All work stays restricted to testnet and paper trading contexts with no live market access or asset handling. Backtest sessions apply walk forward methods and fitness scoring to confirm pattern stability across regimes. Results document repeatable gap tendencies under controlled conditions suitable for strategy refinement. Validation requires passing host gates and continuous integration checks before acceptance.

<!-- drafted by the CIOS dev queue (job #16061, model tier large); merged on green CI, reported -->
## Historical study of weekend gap behavior on kraken BTC/USDT paper data

This section examines weekend price gaps in BTC/USDT using only 2025-2026 Kraken paper records processed through CIOS. All analysis stays within testnet bounds and employs paper backtest modules for gap detection and risk measurement. Paper data feeds into walkforward routines that isolate overnight and weekend intervals without any live order execution. Metrics track gap size, subsequent reversion, and drawdown impact via fixed-point fitness calculations. CIOS kernel components such as paper_risk and paper_drawdown supply the evaluation logic. Fallback model chain runs first on gemini, then groq, then openrouter, then local to generate regime labels. Results show average weekend gaps of moderate size with partial Monday reversions in the sampled periods. Tests confirm that removal of the gap filter increases reported drawdown on the same paper dataset. Host gate checks and CI runs remain green only when the paper-only path is preserved. The study produces no mainnet artifacts and records outcomes solely for internal validation.
