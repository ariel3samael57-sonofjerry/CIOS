# Paper Study Of Eth Usdt Weekend Gap Freq

<!-- drafted by the CIOS dev queue (job #4604, model tier large); merged on green CI, reported -->
## Paper study of ETH/USDT weekend gap frequency 2024-2026

Historical analysis of ETH/USDT price gaps over weekends from 2024 through 2026 relies on paper-only methods. The study draws from kernel components that support backtesting and regime detection without any mainnet activity or live orders. Paper backtest routines and Kraken harness files enable rolling window calculations on archived data. Risk budget and fitness modules provide configurable scoring for gap frequency metrics. All processing stays within test vectors and simulation paths. The cios-model runs first, with fallback to gemini, groq, openrouter, and local execution if needed. Output remains limited to documented results in queue storage. Changes follow additive rules only and require green CI before any local commit. This approach keeps the work testable and confined to historical records.
