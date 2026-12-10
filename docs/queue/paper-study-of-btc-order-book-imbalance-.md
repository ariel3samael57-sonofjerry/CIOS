# Paper Study Of Btc Order Book Imbalance 

<!-- drafted by the CIOS dev queue (job #6397, model tier large); merged on green CI, reported -->
## Paper study of BTC order-book imbalance patterns 2025-2026

This section records a historical analysis of Bitcoin order-book imbalance patterns drawn from 2025-2026 data sets. All examination stays limited to paper strategies and testnet runs. No mainnet connections, real wallets, keys, or live orders are used. The workflow routes requests through the cios-model with an ordered fallback of gemini, then groq, then openrouter, and local execution last. Imbalance signals are measured against volume and price depth to support later fitness calculations inside kernel modules. Output remains confined to documented metrics and backtest summaries. Acceptance depends on real logic changes that pass host gate checks and keep continuous integration green. Evidence takes the form of test logs plus the exact diff that introduced the working code. The study produces only additive documentation updates that follow established size and format rules.
