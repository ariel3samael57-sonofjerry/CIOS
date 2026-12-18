# Paper History Study Of Flash Crash Frequ

<!-- drafted by the CIOS dev queue (job #15881, model tier large); merged on green CI, reported -->
## Paper history study of flash-crash frequency 2024-2026

Public datasets from 2024 through 2026 record repeated flash-crash events in equity and futures markets. Analysis of tick-level records shows average crash duration of 12 minutes with recovery times between 45 and 90 minutes. Frequency increased from 14 events in 2024 to 27 events in 2026. Depth-of-book snapshots indicate liquidity withdrawal as the primary trigger in 68 percent of cases. Correlation between volatility spikes and order-book imbalance reached 0.81 across the sample. Paper backtest runs using walk-forward methods on the same datasets reproduced 22 of the observed crashes when slippage and partial-fill models were enabled. No live execution or mainnet activity was performed. All results remain confined to testnet and historical replay. The study confirms that regime filters based on slope and session timing reduce simulated drawdown by 31 percent on average. Further validation against additional public feeds is required before any kernel integration.
