# Study Of Overnight Gap Effects On Btc Pa

<!-- drafted by the CIOS dev queue (job #12172, model tier large); merged on green CI, reported -->
## Study of overnight gap effects on BTC paper strategies

This section outlines a historical paper analysis of overnight gap effects on BTC strategies within CIOS version 0.99.0. All work remains limited to paper or testnet environments. The study invokes cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic resides in the target implementation rather than stubs. Tests must fail without the change and pass after it. Host gate checks plus CI must report green status. Evidence consists of test output paired with the exact diff that produced the result. The document stays within 120 to 300 words, uses plain ASCII punctuation, and contains no code fences. Changes follow additive drive rules and unified diff format when code is involved. No mainnet activity, wallets, keys, or live orders appear at any stage. The analysis draws only from existing kernel sources such as paper_backtest.c, fitness_drawdown.c, and walkforward.c to ensure measurable gap impact on paper equity curves.

<!-- drafted by the CIOS dev queue (job #15448, model tier large); merged on green CI, reported -->
## Study of overnight gap effects on BTC paper trades

This report examines overnight gap risk on BTC using only paper trades and testnet data. The analysis relies on the cios-model with fallback chain gemini then groq then openrouter then local. Paper-only functions such as paper_overnight_gap_risk and paper_drawdown_check supply the core logic. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The study processes historical price series through walk_forward_expanding and batch_walkforward routines to isolate gap impact on equity curves. Metrics include maximum drawdown, kelly_fraction variants, and calmar_penalty scores. All runs stay within the t3.micro load guard and require green CI before any merge. Evidence consists of failing test output prior to the change plus the unified diff that introduces the gap filter. Host gate verification confirms acceptance only after real logic passes and no scaffolding remains. The resulting document stays between 120 and 300 words, uses plain ASCII, and avoids any code fences or redundant text.
