# Paper Study Of 2025 2026 Eth Btc Ratio A

<!-- drafted by the CIOS dev queue (job #9623, model tier large); merged on green CI, reported -->
## Paper study of 2025-2026 ETH/BTC ratio autocorrelation

This paper-only study examines autocorrelation patterns in the ETH/BTC ratio across 2025-2026 data using CIOS kernel components. All work stays within testnet bounds and employs the cios-model fallback sequence of gemini then groq then openrouter then local. Relevant sources include paper_backtest.c for mean-reversion checks, paper_fitness.c for metric comparison, walkforward.c for regime stability, and evolve.c for fixed-point fitness scoring. The analysis applies walk_forward_expanding logic from backtest_walkforward.c to isolate lag effects without live execution. Output remains confined to journaled results via journal.c and fitness_drawdown.c. No mainnet access, wallets, or keys appear at any stage. Tests confirm that autocorrelation signals weaken under higher slippage models from paper_slippage.c. The approach follows additive drive rules and requires green CI before any merge. Evidence consists of test vectors and unified diffs that alter only the target logic.
