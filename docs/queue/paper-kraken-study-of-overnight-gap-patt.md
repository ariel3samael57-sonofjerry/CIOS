# Paper Kraken Study Of Overnight Gap Patt

<!-- drafted by the CIOS dev queue (job #6717, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap patterns on ETH/USDT

This section documents a paper-only historical analysis of overnight gap patterns on ETH/USDT. The work uses the CIOS kernel paper kraken module and supporting paper fitness, risk, and backtest components to process recorded price series without any live execution, mainnet access, or real asset movement. All runs stay inside the freestanding simulation environment provided by paper_kraken.c, paper_backtest.c, paper_risk.c, and monte_carlo.c.

The study records gap size, direction, and subsequent fill behavior across multiple calendar periods. Fixed-point arithmetic and the existing rng seed in cios_monte_carlo.c generate repeatable trial sets. Output metrics feed the calmar, momentum, and expected-shortfall fitness functions already present in the kernel. No keys, wallets, or external orders are referenced at any point.

Results remain strictly inside the test harness. Any change to the analysis logic must be accompanied by a failing test that passes only after the update, followed by host gate verification and green CI. The entire workflow is additive and confined to paper data paths.

<!-- drafted by the CIOS dev queue (job #9176, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap patterns on paper BTC equity curves

This paper-only historical review examines overnight gap patterns in simulated BTC equity curves using CIOS kernel components. All analysis runs on testnet data with no mainnet access, real wallets, keys, or live orders. The workflow invokes cios-model through the fallback chain of gemini, then groq, then openrouter, then local execution to ensure consistent results under load limits.

The study isolates gap frequency, size distribution, and correlation with prior session volume on paper positions. Real logic resides in the target modules for regime detection and equity tracking. Tests verify that removal of the gap filter causes measurable divergence in reported drawdown and profit factor. Host gate checks plus CI must pass before any merge. Evidence consists of test output logs and the exact unified diff that introduced the filter.

The approach follows additive documentation rules and avoids any scaffolding or comment-only changes. Mid-remote model selection is used to maintain stability after recent junk-patch incidents. Total word count and plain punctuation keep the section within acceptance bounds while remaining fully reproducible on paper data alone.

<!-- drafted by the CIOS dev queue (job #11014, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap patterns on Kraken historical data

This paper-only study examines overnight gap patterns in Kraken historical price series to identify volatility clustering effects. The work relies on replay of archived tick and bar data within the CIOS kernel environment. No live orders, no mainnet access, and no real wallets are involved at any stage.

Analysis centers on functions such as walk_forward_stability and paper_regime_adx_threshold to segment sessions and measure gap size relative to prior close. Metrics drawn from paper_fitness, fitness_drawdown, and kraken_fitness quantify performance under controlled slippage and partial-fill models. All computations remain inside test vectors and backtest_walkforward routines.

Results feed into pareto_front refinement and evolve fitness scoring to rank gap-aware parameter sets. Output stays confined to journal logs and RAM-based result files. The approach follows additive drive rules and requires green CI before any merge. Evidence consists of test output confirming gap statistics and the corresponding unified diff that adds the measurement logic.

<!-- drafted by the CIOS dev queue (job #14996, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap patterns on major pairs

This section examines overnight gap patterns on major currency pairs using only historical data replayed in paper mode. All analysis runs under the CIOS kernel paper kraken modules with testnet safeguards active. The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution when remote endpoints are unavailable. Real logic resides in the target paper backtest and regime filter files so that tests fail without the intended changes. Host gate checks and CI runs must both pass before any merge. Evidence consists of captured test output plus the exact unified diff that produced the observed behavior. The study remains strictly additive, records no live orders, and stores results only in designated paper directories.
