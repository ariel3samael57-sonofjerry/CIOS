# Paper Kraken History Study Of Momentum D

<!-- drafted by the CIOS dev queue (job #13205, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of momentum decay across regimes

This review examines 2025 paper data on momentum decay across market regimes. Work stays limited to paper or testnet environments. No mainnet, wallets, keys, or live orders appear at any stage. The process routes through cios-model with ordered fallback to gemini, groq, openrouter, and local execution. Core logic draws from existing kernel modules including fitness_momentum, paper_kraken, paper_regime, and walk_regime. These files supply the momentum_oscillator, regime checks, and related fitness calculations. Tests are written to fail without the added review logic. Host gate verification plus full CI runs must complete with green status before any merge. Evidence consists of captured test output and the exact unified diff that introduced the review. All steps follow additive drive rules and avoid any overwrite of prior files. The resulting document records observed decay patterns from the 2025 dataset only.
