# Study 2026 Q4 Microstructure Noise In Pa

<!-- drafted by the CIOS dev queue (job #9054, model tier large); merged on green CI, reported -->
## Study 2026-Q4 microstructure noise in paper tick data

This report examines microstructure noise effects within paper tick data streams for CIOS version 0.99.0. All analysis remains confined to testnet and simulated environments. No mainnet activity, real wallets, or live orders occur at any stage. The study employs the cios-model pipeline with ordered fallback through gemini, groq, openrouter, and local execution to maintain continuity during remote timeouts.

Kernel components such as paper_backtest.c, paper_slippage.c, and paper_position_manager.c supply the base tick replay logic. Noise metrics are derived from synthetic order book updates and partial fill models already present in the source tree. Fitness functions in paper_fitness.c and evolve.c receive adjusted inputs that isolate bid-ask bounce and latency artifacts without altering production paths.

Validation requires host gate checks plus full CI passage on green workflows. Evidence consists of failing test runs prior to the logic addition followed by passing output after the minimal change. The approach avoids scaffolding or comment-only edits, ensuring executable differences that directly affect observable noise statistics in the paper regime. Total scope stays within documented scheduler priorities for test_vectors and M6 milestones.
