# Historical Study Of Btc Dominance Impact

<!-- drafted by the CIOS dev queue (job #4916, model tier large); merged on green CI, reported -->
## Historical study of BTC dominance impact on alt pairs

Paper krakenbot research examined BTC dominance shifts against alt pair performance using only testnet and historical data feeds. The study applied cios-model with the fallback chain of gemini, then groq, then openrouter, then local inference to generate regime labels and backtest signals. Thirty-day rolling windows isolated dominance spikes and measured mean-reversion responses on alt pairs while enforcing strict paper-only execution. Risk parameters stayed within configurable budget limits and never triggered live orders or wallet access. Downside deviation and Calmar-weighted fitness scores ranked outcomes across multiple volatility regimes. Monte Carlo robustness checks confirmed stability before any scheduler assignment. All results remained additive within the documented queue and respected load limits on the test platform. The approach avoided mainnet exposure and produced dated lesson entries for future reference.
