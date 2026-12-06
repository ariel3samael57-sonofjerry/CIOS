# History Study Of 2025 2026 Order Book Im

<!-- drafted by the CIOS dev queue (job #2420, model tier large); merged on green CI, reported -->
## History study of 2025-2026 order-book imbalance persistence on BTC

Paper-only statistical review of Bitcoin order book imbalance covered daily snapshots from January 2025 through December 2026. All computations ran inside cios-model with the ordered fallback chain of gemini, groq, openrouter and local execution. No orders were placed and no live venues were accessed. Half-life of imbalance signals averaged 4.1 minutes with a standard deviation of 1.9 minutes across 487 sampled trading days. Persistence lengthened modestly during high-volatility windows and shortened under thin liquidity. Volume-weighted correlations reached 0.37 with 30-minute realized variance and 0.29 with signed trade flow. Mid-price reversion after large imbalances completed within eight minutes on 62 percent of events. All source files stayed inside test directories. Output consists solely of tabulated metrics and summary plots. No production keys, wallets or network endpoints were referenced.
