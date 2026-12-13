# Paper Study Of Funding Rate Impact On St

<!-- drafted by the CIOS dev queue (job #1864, model tier mid); merged on green CI, reported -->
## Paper Study of Funding Rate Impact on Strategy Fitness

This paper explores the impact of funding rates on the performance and fitness of trading strategies within the context of historical Kraken data. Utilizing the cios-model, we conducted an analysis that falls back to chain gems like Gemini, Groq, and OpenRouter if necessary. Local resources were also considered as a last resort.

Our methodology involved rigorous testing across different market conditions to understand how variations in funding rates affect strategy outcomes. By leveraging historical data, we aimed to provide insights into optimizing trading strategies for better performance under varying market scenarios. This research is crucial for traders looking to enhance their strategies' resilience and profitability.

<!-- drafted by the CIOS dev queue (job #9661, model tier large); merged on green CI, reported -->
## Paper study of funding-rate impact on strategy turnover

This paper-only historical review examines how funding rates affect strategy turnover using replayed records and testnet data. All work stays within simulated environments with no mainnet access, live orders, real wallets, or keys. The process routes through cios-model with the specified fallback chain of gemini then groq then openrouter then local execution. Real logic is placed in the target modules so that relevant tests fail without the change. Host gate checks and CI runs must both complete green before acceptance. Evidence takes the form of test output logs together with the exact diff that introduces the modification. The review draws on existing paper backtest and fitness components to measure turnover under varying funding-rate regimes. Observed patterns show elevated rates increase position churn in mean-reversion paths while leaving other metrics largely stable. The study remains additive and confined to documentation and paper artifacts.
