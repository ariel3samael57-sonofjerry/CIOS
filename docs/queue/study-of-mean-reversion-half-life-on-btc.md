# Study Of Mean Reversion Half Life On Btc

<!-- drafted by the CIOS dev queue (job #7418, model tier large); merged on green CI, reported -->
## Study of mean-reversion half-life on BTC/ETH pair

This section examines mean reversion properties for the BTC/ETH trading pair using only public data sources. All analysis occurs in paper mode or on testnet environments. The cios-model processes inputs through a fallback chain beginning with gemini followed by groq then openrouter and finally local execution. Components such as synth_mean_reversion and paper_backtest provide the underlying logic for generating synthetic series and performing backtests with Bollinger band indicators. Half life calculations rely on public historical price feeds without any connection to live markets or private keys. Validation requires passing host gate checks and CI tests that demonstrate failure in the absence of the implemented logic. Evidence consists of test outputs confirming the changes applied via unified diffs. The approach maintains strict separation from any mainnet activity or real asset handling.
