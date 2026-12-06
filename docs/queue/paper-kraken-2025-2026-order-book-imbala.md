# Paper Kraken 2025 2026 Order Book Imbala

<!-- drafted by the CIOS dev queue (job #2634, model tier large); merged on green CI, reported -->
## Paper Kraken: 2025-2026 order-book imbalance pattern report

This paper-only historical study examines order-book imbalance patterns recorded across 2025 and 2026. All work uses testnet feeds and simulated environments. No mainnet activity, real wallets, keys, or live orders occur. The cios-model processes the data through the fallback chain of gemini, then groq, then openrouter, and finally local execution. Kernel components handle memory allocation, scheduling, and file operations during each run. Observed imbalances cluster around recurring session boundaries and volume shifts. Metrics track bid-ask deviations and weighted order flow without any external transmission. Results remain confined to internal logs and paper backtest outputs. Repeated simulation cycles confirm pattern stability under controlled conditions. The study supports further internal evaluation while maintaining complete separation from production systems.
