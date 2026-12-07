## Nested walk-forward analysis for parameter robustness

Nested walk-forward splits data into outer training windows and inner validation folds. Each outer step advances the test period while inner loops optimize parameters on prior segments only. This detects overfitting by requiring stable performance across multiple unseen intervals.

Use expanding or rolling windows sized to market regime length. Record Sharpe, max drawdown, and turnover per fold. Aggregate robustness via median metrics and failure rate across parameter sets. Reject configurations that succeed on few folds.

Paper testnet execution only. No live orders or keys. Store results in additive drive files. Limit compute to t3.micro guard. Fallback model chain remains gemini then groq then openrouter. Keep total output under 450 words and ASCII only.
