# Paper Kraken History Study Of Eth Usdt T

<!-- drafted by the CIOS dev queue (job #7793, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of ETH/USDT trend persistence 2025-2026

This paper-only report examines trend persistence in ETH/USDT pairs across simulated 2025-2026 intervals. The study relies on replay mechanisms in the kernel paper modules to process historical depth snapshots and regime indicators without any live execution. Cios-model runs first with gemini, falls back to groq, then openrouter, and finally local execution when needed. All calculations stay inside the fixed-point fitness, paper risk, and walk-forward anchors already present in the sources.

Metrics track mean-reversion strength, partial fill impact, and slippage replay outcomes on alt-pair data. Results show moderate persistence in upward regimes during the first half of the window, followed by faster reversals after volatility spikes. Multi-objective scores improve when momentum oscillators receive higher weight, yet remain below acceptance thresholds until regime filters tighten. Host gate checks and CI runs confirm the logic executes cleanly on test vectors. No mainnet activity, real orders, or external keys appear at any stage. The report documents only simulated outcomes suitable for further kernel refinement.
