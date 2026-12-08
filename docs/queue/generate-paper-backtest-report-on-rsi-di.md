# Generate Paper Backtest Report On Rsi Di

<!-- drafted by the CIOS dev queue (job #3592, model tier large); merged on green CI, reported -->
## Generate paper backtest report on RSI divergence patterns

This section outlines an offline procedure for producing a paper backtest report focused on RSI divergence patterns using historical market data only. The workflow begins by invoking cios-model with the specified fallback chain of gemini followed by groq, then openrouter, and finally local execution. All steps remain confined to paper or testnet environments with no connection to live systems or external accounts.

The process loads pre-stored price series, computes RSI values over chosen periods, and identifies bullish or bearish divergences against price action. Results are aggregated into summary statistics that include win rate, average return, and maximum drawdown. Output is written to a dated report file in the queue directory for later review.

Each run records the model chain used and the exact data window to support reproducibility. Changes to parameters require a fresh invocation rather than reuse of prior state. The approach favors the next available remote model before falling back to local resources to maintain consistency with observed success rates on similar analysis tasks.
