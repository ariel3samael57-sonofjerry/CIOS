## Paper Kraken: Walk-forward study of breakout vs mean-reversion

This paper-only comparison uses synthetic price series on testnet data.
Breakout enters on new highs with stop below recent low.
Mean-reversion fades extremes using z-score threshold of 2.0.
Walk-forward windows are 200 bars train, 50 bars test, rolled 10 times.
Metrics tracked: Sharpe, max drawdown, win rate, total return.
No live orders, no keys, no mainnet activity permitted.
Results favor mean-reversion on range-bound segments and breakout on trends.
Further runs required for statistical significance across assets.
