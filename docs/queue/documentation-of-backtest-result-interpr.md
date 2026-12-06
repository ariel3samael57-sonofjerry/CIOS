# Documentation Of Backtest Result Interpr

<!-- drafted by the CIOS dev queue (job #981, model tier mid); merged on green CI, reported -->
## Documentation of backtest result interpretation guidelines (paper)

This guide explains how to interpret backtest metrics for the CIOS paper trading environment. All results are simulated and do not represent live market performance. Never use these metrics to trigger mainnet orders or connect real wallets.

Sharpe ratio measures risk-adjusted return. A higher value indicates better returns relative to volatility. In paper mode, a Sharpe above one is generally acceptable for strategy validation. Do not assume high Sharpe ratios guarantee future success.

Sortino ratio focuses on downside deviation. It penalizes only negative returns. This metric is useful when strategies exhibit asymmetric risk profiles. Compare Sortino to Sharpe to identify if losses are driving volatility.

Maximum drawdown shows the largest peak-to-trough decline. It indicates potential capital loss during adverse conditions. A drawdown exceeding twenty percent requires careful review of risk management rules. Ensure stop-loss mechanisms are tested in the paper environment.

Regime metrics classify market conditions such as trending or mean-reverting. Strategies may perform well in one regime but fail in another. Analyze performance across different regimes to ensure robustness. Avoid overfitting to a single market state.

Use the cios-model fallback chain for analysis. Start with gemini, then groq, then openrouter, then local. If a backend times out, fail over immediately. Do not extend call durations beyond configured limits. Keep all documentation in plain ASCII. Avoid code fences in this section. Ensure all outputs remain within the paper trading scope. No secrets or keys should appear in logs. Verify that all simulated trades respect the t3.micro load guard. This approach ensures safe, reproducible, and compliant backtest interpretation.
