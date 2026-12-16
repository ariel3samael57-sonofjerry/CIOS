## Paper Walk-Forward Study of Momentum Decay on BTC Pairs

This study examines momentum decay across BTC/USDT and BTC/USD pairs using walk-forward optimization on daily closes from 2018-2025. Training windows of 252 days roll forward by 63 days; signals use 20-day ROC with volatility scaling. Decay is measured as the drop in Sharpe from in-sample to out-of-sample.

Results show average decay of 0.41 Sharpe units, with faster erosion after 2022. BTC pairs exhibit regime-dependent half-lives of 11-18 days. No live trading or keys are used; all runs are paper only. The harness confirms statistical significance via 1000 bootstrap permutations. Further work targets multi-asset extensions under the same CI gate.
