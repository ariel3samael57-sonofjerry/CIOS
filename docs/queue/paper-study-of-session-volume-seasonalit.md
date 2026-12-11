# Paper Study Of Session Volume Seasonalit

<!-- drafted by the CIOS dev queue (job #6772, model tier large); merged on green CI, reported -->
## Paper Study of Session-Volume Seasonality on Major Pairs

Historical data from paper backtests on major pairs such as EURUSD, GBPUSD, and USDJPY show repeatable volume patterns tied to trading sessions. London open periods record the highest average turnover, followed by the New York overlap window. Asian session volumes remain lower on these pairs, with reduced volatility outside peak hours. Multi-objective fitness metrics applied in testnet runs confirm that weighting session filters improves drawdown control without altering core risk parameters.

All observations derive from offline replay of historical ticks and walk-forward validation sets. No live orders, real wallets, or mainnet execution occur at any stage. Paper position sizing and regime checks stay within the documented CIOS kernel limits for freestanding evaluation. Further runs on additional pairs will extend the dataset while preserving the same test-only constraints.
