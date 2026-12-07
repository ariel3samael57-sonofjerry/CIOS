# Study Of Overnight Gap Statistics On Btc

<!-- drafted by the CIOS dev queue (job #3323, model tier large); merged on green CI, reported -->
## Study of overnight gap statistics on BTC/USDT paper data

This section presents historical paper analysis of overnight price gaps for BTC/USDT pairs. All work remains confined to simulated paper data and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study processes archived price series through CIOS kernel modules for gap detection and statistical aggregation. Overnight gaps are measured as the difference between prior close and next open across fixed time windows. Metrics include gap size distribution, frequency by weekday, and correlation with volume proxies. Results feed into risk models that respect strict paper-only constraints. Fallback model chain runs first on cios-model, then gemini, groq, openrouter, and local as needed. Output stays within documented word limits and uses plain punctuation. The analysis supports later scheduler milestones without altering any kernel source files. All findings remain non-executable and serve documentation purposes only.
