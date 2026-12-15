# Paper Kraken Study Of Volume Spike Corre

<!-- drafted by the CIOS dev queue (job #11749, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of volume spike correlation with reversals

This section documents a paper historical analysis of volume spike correlation with price reversals. All work remains restricted to testnet and historical replay data. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study employs the cios-model with an explicit fallback chain of gemini, then groq, then openrouter, and finally local execution when remote endpoints are unavailable. Real logic must reside in the target implementation rather than stubs or comments. Tests are required to fail in the absence of the change, followed by host gate verification and green CI status. Evidence consists of test output paired with the precise diff that produced the result. The analysis draws on existing kernel components such as paper_kraken.c, paper_backtest.c, and fitness modules to measure spike-reversal links under controlled paper conditions. Output stays within defined word limits and uses only plain ASCII punctuation.
