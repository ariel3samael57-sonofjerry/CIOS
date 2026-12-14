# Study Of Overnight Funding Rate Impact O

<!-- drafted by the CIOS dev queue (job #9855, model tier large); merged on green CI, reported -->
## Study of overnight funding rate impact on paper futures strategies

This document summarizes a paper-only historical analysis of overnight funding rate effects on futures trading strategies within the CIOS kernel environment. All simulations remain confined to testnet and historical replay data. No mainnet connections or live positions occur at any stage.

Analysis proceeds via cios-model employing a fallback sequence of gemini followed by groq, openrouter, and local execution if needed. The study incorporates real logic for rate impact calculations directly in the target modules rather than placeholder implementations.

Tests verify that strategy performance metrics degrade without the funding rate adjustments, confirming the necessity of the implemented changes. Host gate checks and continuous integration pipelines pass with green status after application of the modifications.

Supporting evidence consists of captured test outputs demonstrating metric shifts and the corresponding unified diff that introduces the core computation functions. The approach adheres to additive development practices and avoids any deletion of existing files or introduction of secrets.

The examination focuses on mean-reversion and momentum based approaches applied to synthetic equity curves derived from historical price series. Funding rate adjustments are computed using fixed-point arithmetic to maintain compatibility with the freestanding kernel constraints. Multiple walk-forward validation windows establish robustness across varying market regimes observed in the paper datasets.

Results indicate that ignoring overnight costs leads to overstated profitability in longer holding periods. Integration occurs through the paper fitness evaluation paths to ensure consistent scoring during evolutionary optimization runs.

All operations respect the load guard on t3.micro instances and produce only additive updates to the documentation and supporting test vectors.
