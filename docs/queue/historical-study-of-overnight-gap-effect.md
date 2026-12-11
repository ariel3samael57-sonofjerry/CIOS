# Historical Study Of Overnight Gap Effect

<!-- drafted by the CIOS dev queue (job #7998, model tier large); merged on green CI, reported -->
## Historical study of overnight gap effects on BTC futures

This paper research report examines overnight gap effects in BTC futures using historical replay on paper data sets only. The analysis processes time series from multiple sessions to measure gap size, frequency, and reversal rates after gaps. All work stays within testnet bounds with no live orders or external connections. Fixed-point fitness calculations evaluate strategy responses to observed gaps while respecting multi-objective criteria for profit and drawdown. Walk-forward validation on paper records confirms stability across regimes. The study records gap statistics in a controlled environment and applies regime filters derived from prior paper backtests. Results show larger gaps associate with elevated next-session volatility in the replayed data. No mainnet activity, wallets, or keys appear in any step. Evidence consists of test output logs and the corresponding change diff that passes host gate checks.
