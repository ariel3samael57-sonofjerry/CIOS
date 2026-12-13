# Paper Kraken Study Of High Volatility Da

<!-- drafted by the CIOS dev queue (job #9134, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of high-volatility day clustering patterns

This paper-only history study examines high-volatility day clustering patterns to refine fitness calculations. All work stays within paper and testnet bounds. No mainnet access, real wallets, keys, secrets, or live orders are used.

The cios-model runs with the fallback chain of gemini, then groq, then openrouter, and local last. Real logic for cluster detection is placed in the target modules. Tests fail without the change. Host gate review plus green CI status are required before merge. Evidence includes test output and the exact diff.

Development follows additive rules only. Existing paper kraken files supply the base for regime and backtest logic. The study processes historical returns to measure cluster frequency and duration. Results feed directly into fitness scoring without extra layers or repeated calls. Output remains concise and factual.
