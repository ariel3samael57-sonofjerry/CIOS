# Study Of Overnight Gap Effects On Btc Pa

<!-- drafted by the CIOS dev queue (job #12172, model tier large); merged on green CI, reported -->
## Study of overnight gap effects on BTC paper strategies

This section outlines a historical paper analysis of overnight gap effects on BTC strategies within CIOS version 0.99.0. All work remains limited to paper or testnet environments. The study invokes cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic resides in the target implementation rather than stubs. Tests must fail without the change and pass after it. Host gate checks plus CI must report green status. Evidence consists of test output paired with the exact diff that produced the result. The document stays within 120 to 300 words, uses plain ASCII punctuation, and contains no code fences. Changes follow additive drive rules and unified diff format when code is involved. No mainnet activity, wallets, keys, or live orders appear at any stage. The analysis draws only from existing kernel sources such as paper_backtest.c, fitness_drawdown.c, and walkforward.c to ensure measurable gap impact on paper equity curves.
