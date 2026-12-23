# Paper Kraken Study 2026 Q4 Liquidity Pat

<!-- drafted by the CIOS dev queue (job #16778, model tier tiny); merged on green CI, reported -->
## Paper Kraken: Study 2026-Q4 liquidity patterns in paper data

This section documents the analysis of historical spread and depth data to refine paper execution assumptions for the fourth quarter of 2026. The primary objective is to quantify liquidity conditions without engaging mainnet infrastructure. All operations remain strictly within paper or testnet environments. No real wallets, private keys, or live trading orders are involved. The system prohibits any start-live commands during this study phase.

The analysis focuses on bid-ask spread volatility and order book depth metrics. Historical data is processed to identify periods of thin liquidity where slippage costs increase. These insights inform the paper execution engine, allowing it to simulate realistic fill rates and price impact. By modeling these dynamics, the system improves the accuracy of backtesting results. The goal is to ensure that paper trading outcomes reflect actual market friction.

Implementation requires real logic in the target module. Stub functions or comment-only scaffolding are unacceptable. The code must contain functional algorithms for spread calculation and depth aggregation. Tests must be designed to fail if the logic is missing or incorrect. This ensures that the implementation is substantive. The host gate must pass before the change is considered complete. Continuous integration must remain green throughout the development cycle.

Evidence for this work includes test output logs and the unified diff showing the specific changes. The diff must apply cleanly using git apply. It should contain complete hunks and avoid three-way merge conflicts. The patch format must be recountable and precise. This approach prevents junk patches and ensures code quality.

The model chain for this task follows a specific fallback order. The primary model is cios-model. If it fails, the system falls back to gemini, then groq, then openrouter, and finally local inference. If a backend times out, the system immediately fails over to the next remote in the chain. It does not lengthen a single call past the configured cap. This strategy prevents timeouts and ensures reliable execution. The entire process adheres to no-waste principles, minimizing token usage and redundant calls. Every component must earn its place in the final output.
