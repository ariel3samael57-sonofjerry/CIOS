## Paper Backtest of Mean-Reversion Family Strategies

This document outlines a paper-only backtest for mean-reversion strategies using the existing harness. Focus remains on walk-forward validation with synthetic or historical test data. No mainnet activity, no live orders, and no real keys are involved at any stage.

Strategies considered include simple pairs trading, Bollinger band reversion, and Ornstein-Uhlenbeck processes. Each run employs the cios-model fallback chain: gemini first, then groq, openrouter, and local only if needed. Timeouts trigger immediate failover without extending call duration.

All tests stay within t3.micro load limits. Results are recorded only after CI passes. Drive writes remain additive. The harness records metrics such as Sharpe, max drawdown, and turnover under strict paper constraints.

Implementation stays in SEAL or Reptilian layers where possible. Python bootstrap is used solely to seed data files. No C kernel changes are required for this initial paper phase. Future extension may add test_vectors once the 100-450 word scope is validated.
