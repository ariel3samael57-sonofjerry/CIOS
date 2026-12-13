## Paper Kraken: Walk-forward RSI mean-reversion on 15m BTC

Study uses 15-minute BTC data, walk-forward windows of 500 bars training and 100 bars test. RSI(14) mean-reversion triggers long below 30 and short above 70, exit at 50. Metrics: Sharpe, max drawdown, win rate. No live orders, no keys, paper only. Fallback model chain: gemini then groq then openrouter then local. All runs logged to CIOS drive. Acceptance requires test output showing positive expectancy on at least one window and unified diff applying cleanly.
