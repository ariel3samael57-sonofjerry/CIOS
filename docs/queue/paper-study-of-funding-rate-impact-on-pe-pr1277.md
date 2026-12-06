# Paper Study Of Funding Rate Impact On Pe

<!-- drafted by the CIOS dev queue (job #2220, model tier large); merged on green CI, reported -->
## Paper study of funding rate impact on perpetual strategy returns

This section examines historical funding rate data and its measured effects on returns from perpetual futures strategies. All analysis remains paper based or confined to testnet environments. No mainnet activity, real wallets, live orders, or production keys are involved at any stage.

The study draws on archived exchange records to quantify how positive and negative funding rates alter net performance across holding periods. Metrics include cumulative return deviation, drawdown frequency, and volatility adjusted yield. Models run through the cios-model pipeline with ordered fallbacks: gemini first, followed by groq, openrouter, and local execution only when prior stages are unavailable.

Data selection follows strict historical windows to avoid forward leakage. Position sizing rules stay fixed during each simulation pass. Output consists of tabulated statistics and time series plots generated from replayed market snapshots. Results feed into later CIOS documentation updates without altering kernel sources or build workflows. All steps respect additive file handling and green CI requirements before any merge.
