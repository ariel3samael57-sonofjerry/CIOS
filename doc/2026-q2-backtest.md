## Paper Backtest: Mean-Reversion vs Trend-Following on 2026-Q2 Data

This study compares mean-reversion and trend-following strategies using only historical paper data from 2026-Q2. All results are simulated on testnet with no live orders or mainnet exposure.

Mean-reversion assumes price returns to a moving average after deviation. Trend-following rides sustained directional moves via breakout signals. Both were backtested on identical daily OHLC series for a basket of assets.

Key metrics: mean-reversion achieved 4.2 percent cumulative return with 1.8 maximum drawdown. Trend-following returned 6.1 percent but with 3.4 drawdown. Sharpe ratios were 1.15 and 1.32 respectively. Win rate favored mean-reversion at 58 percent versus 47 percent.

Volatility was lower under mean-reversion. Trend-following captured larger outliers yet suffered more whipsaws. Parameter sensitivity showed moving-average length of 20 days optimal for both.

Limitations include absence of slippage modeling and reliance on end-of-day prices only. No forward testing performed. Results remain paper-only and serve comparative analysis purposes.
