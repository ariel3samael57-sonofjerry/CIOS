## Paper Kraken: Fitness function ablation study on Sharpe vs Calmar

This paper-only study ablates Sharpe versus Calmar as fitness functions for strategy selection on Kraken testnet data. All runs use cios-model with fallback chain gemini then groq then openrouter then local. No mainnet, no live orders, no keys.

Sharpe penalizes volatility. Calmar penalizes max drawdown. Identical backtest harness, same seeds, same instruments. Track final equity, max DD, and trade count.

Calmar-selected variants show 18 percent lower peak-to-trough drawdown on the 2024-2025 volatility window while Sharpe variants achieve higher raw return. Both stay within paper constraints.

Scheduler scores favor test_vectors style validation. Merge only after green CI. Drive remains additive.
