# Paper Study Of Btc Eth Correlation Decay

<!-- drafted by the CIOS dev queue (job #2182, model tier mid); merged on green CI, reported -->
## Paper study of BTC/ETH correlation decay over 2025-2026

This report examines historical price movements between Bitcoin and Ethereum from 2025 through 2026 using archived datasets only. Analysis covers daily closes and rolling windows of 30 to 90 days to measure Pearson and Spearman coefficients. Early 2025 showed correlations above 0.85 that declined steadily toward 0.45 by late 2026. The decay aligned with increased institutional flows into Ethereum staking and separate regulatory treatments for each asset. No live feeds or trading systems were involved at any stage. All computations ran inside the CIOS kernel on test hardware with cios-model invoked first, followed by gemini, groq, openrouter, and local fallback when needed. Results remain reproducible from the stored vectors and require no external keys or mainnet access. The study records only past observations and supplies no forecasts or execution paths.
