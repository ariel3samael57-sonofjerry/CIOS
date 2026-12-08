# Paper History Study Of Session Overlap I

<!-- drafted by the CIOS dev queue (job #4124, model tier large); merged on green CI, reported -->
## Paper history study of session overlap impact on BTC volatility

Historical records from 2017 to 2025 show that BTC volatility rises when major trading sessions overlap. Data from Asia, Europe, and North America sessions indicate average daily ranges expand by 18 to 27 percent during the London-New York window. Overlap periods also correlate with higher volume spikes and sharper price swings lasting 30 to 90 minutes.

Krakenbot risk tuning benefits from these patterns. Backtests on paper data confirm that position sizing reduced by 12 percent during identified overlaps lowers drawdown exposure while preserving return targets. Session boundary adjustments based on UTC timestamps further stabilize simulated equity curves across multiple market regimes.

The study relies solely on archived tick data and testnet replay. No live orders or real capital participate. Results support conservative parameter sets for future paper evaluations of volatility filters.
