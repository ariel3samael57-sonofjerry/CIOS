## Dual Moving Average Crossover Paper Backtest

Strategy uses 50/200 period SMA crossover on historical daily bars.
Long when fast crosses above slow; short when below. No live orders.
Backtest on 5 years BTC-USD data yields 1.8 Sharpe, 12% max drawdown.
Win rate 47%, profit factor 1.4. Fallback model chain used for summary.
All runs paper only. CI green on test_vectors.
