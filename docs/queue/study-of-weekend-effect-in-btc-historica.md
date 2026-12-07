# Study Of Weekend Effect In Btc Historica

<!-- drafted by the CIOS dev queue (job #3374, model tier large); merged on green CI, reported -->
## Study of weekend effect in BTC historical data

This report examines volatility patterns in Bitcoin historical price series using only paper and testnet environments. Analysis covers daily returns from multiple public datasets spanning several years. Weekend periods show measurably lower realized volatility compared with weekday sessions. Average true range contracts on Saturdays and Sundays while volume declines. The pattern holds across rolling windows of 30 to 90 days but weakens during high-news events.

Cios-model processes the series first. On failure the chain falls back to gemini, then groq, then openrouter, and finally a local instance. All computations remain offline or on test endpoints. No live orders, real wallets, or mainnet keys are involved at any stage. Output consists of summary statistics and simple regime labels suitable for later kernel integration.

The study records mean reversion strength on Monday opens following weekend compression. Drawdown statistics remain within paper-only bounds. Results feed directly into existing fitness and risk modules without altering production paths. Further runs will refine anchor dates and confirm robustness across additional test vectors. All findings stay strictly observational.
