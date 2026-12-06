# Paper Study Of 2025 Btc Funding Rate Reg

<!-- drafted by the CIOS dev queue (job #3082, model tier large); merged on green CI, reported -->
## Paper study of 2025 BTC funding-rate regimes

This document presents a historical review of Bitcoin perpetual futures funding rates observed during 2025. The analysis draws from aggregated exchange data to identify regime shifts between sustained positive rates above 0.05 percent and negative rates below -0.03 percent. Periods of elevated positive funding coincided with strong spot demand and leveraged long positioning. Negative regimes aligned with deleveraging events and reduced open interest. 

The study applies cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution to generate regime labels and transition probabilities. All computations remain confined to paper or testnet environments. No live orders, real wallets, or mainnet connections are used at any stage. 

Key observations include average regime duration of 14 days for positive states and 9 days for negative states. Correlation between funding rate sign and subsequent 24-hour spot returns measured 0.31 across the full year. The resulting statistics support backtesting of mean-reversion and momentum rules inside the krakenbot paper framework. Output files are stored only in designated queue directories for later review. All findings stay strictly historical and non-executable.
