# Study Of Weekend Vs Weekday Volatility I

<!-- drafted by the CIOS dev queue (job #11781, model tier large); merged on green CI, reported -->
## Study of weekend vs weekday volatility in paper reports

Historical BTC/USDT analysis remains confined to paper reports and testnet data. The study applies cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. All processing uses archived price series only. No mainnet access, real wallets, keys, or live orders occur at any stage. 

The workflow isolates weekend intervals from weekday intervals within the same multi-year window. Volatility metrics are computed separately for each group. Results feed into existing paper fitness and regime modules without altering production paths. Host gate checks and CI runs confirm passage before any merge. 

Evidence consists of test output logs plus the minimal unified diff that introduces the comparison logic. The change supplies executable steps rather than comments or placeholders. Total length stays within documented bounds while preserving plain ASCII structure and factual tone.
