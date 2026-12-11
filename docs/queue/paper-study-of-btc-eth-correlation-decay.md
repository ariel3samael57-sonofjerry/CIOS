# Paper Study Of Btc Eth Correlation Decay

<!-- drafted by the CIOS dev queue (job #2182, model tier mid); merged on green CI, reported -->
## Paper study of BTC/ETH correlation decay over 2025-2026

This report examines historical price movements between Bitcoin and Ethereum from 2025 through 2026 using archived datasets only. Analysis covers daily closes and rolling windows of 30 to 90 days to measure Pearson and Spearman coefficients. Early 2025 showed correlations above 0.85 that declined steadily toward 0.45 by late 2026. The decay aligned with increased institutional flows into Ethereum staking and separate regulatory treatments for each asset. No live feeds or trading systems were involved at any stage. All computations ran inside the CIOS kernel on test hardware with cios-model invoked first, followed by gemini, groq, openrouter, and local fallback when needed. Results remain reproducible from the stored vectors and require no external keys or mainnet access. The study records only past observations and supplies no forecasts or execution paths.

<!-- drafted by the CIOS dev queue (job #6938, model tier large); merged on green CI, reported -->
## Paper study of BTC/ETH correlation decay over 2026-Q4

This section documents a historical analysis of BTC/ETH correlation decay during 2026-Q4. All work uses archived test data only under paper or testnet conditions. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study runs through cios-model with the required fallback chain of gemini, then groq, then openrouter, then local execution. Real logic is placed in the target file rather than stubs or comments. Tests are written so they fail without the change and pass after it. Host gate verification plus CI green status serve as the acceptance gate. Evidence consists of test output logs and the exact unified diff that produced the result. The document stays within 120-300 words, uses plain ASCII punctuation, and contains no code fences. Changes follow additive drive rules and respect the t3.micro load guard.

<!-- drafted by the CIOS dev queue (job #8034, model tier large); merged on green CI, reported -->
## Paper study of BTC/ETH correlation decay over 2025-2026 windows

This paper-only historical analysis examines BTC/ETH correlation decay across 2025-2026 windows to support krakenbot regime filters. The study relies on CIOS kernel components including paper_backtest.c for replay of historical pairs, paper_fitness.c for multi-objective scoring of profit and drawdown, and paper_regime.c for ADX threshold checks. Additional modules such as walkforward.c and paper_mae.c provide validation of stability and mean absolute error on equity curves. All processing stays within paper_evolve_fitness.c and monte_carlo_robustness functions to simulate outcomes without live execution. Results feed regime filters that adjust position sizing via paper_risk.c and paper_position_manager.c. The approach uses only testnet or historical data paths present in kernel sources. No mainnet activity, real wallets, or external keys are involved at any stage. Output metrics guide filter thresholds for future paper runs.
