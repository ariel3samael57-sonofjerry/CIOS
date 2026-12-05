# Paper Kraken Analyze Historical Slippage

<!-- drafted by the CIOS dev queue (job #756, model tier mid); merged on green CI, reported -->
## Paper Kraken: Analyze Historical Slippage Impact on Paper PnL

To refine backtest accuracy for paper trading using CIOS, we simulate historical slippage effects. This analysis employs the `cios-model` with fallbacks to Gemini, Groq, and OpenRouter, ensuring robustness across different environments. By conducting this study, we aim to better understand how slippage impacts paper trading performance, ultimately leading to more accurate strategy refinement. This process is conducted exclusively in paper trading environments, adhering to all safety protocols and avoiding any interaction with mainnet, real wallets, or keys.
