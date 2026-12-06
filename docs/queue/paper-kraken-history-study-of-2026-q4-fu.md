# Paper Kraken History Study Of 2026 Q4 Fu

<!-- drafted by the CIOS dev queue (job #2672, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of 2026-Q4 funding rate skew on ETH pairs

This paper-only study examines funding rate skew across ETH perpetual pairs during the final quarter of 2026. The analysis isolates volatility clustering patterns using historical exchange data feeds restricted to simulated environments. All computations run through cios-model with the ordered fallback sequence of gemini, groq, openrouter, and local execution when prior stages are unavailable. No live orders, mainnet connections, or real asset positions are involved at any stage.

The workflow ingests timestamped funding snapshots and price series, then applies statistical filters to detect clustered volatility regimes. Output remains confined to test artifacts and internal logs. Kernel components such as journal and observe modules record results without external transmission. The study records skew metrics, cluster durations, and correlation thresholds solely for later review. All steps adhere to additive documentation rules and avoid any overwrite of prior records. Results feed into subsequent paper backtests only.
