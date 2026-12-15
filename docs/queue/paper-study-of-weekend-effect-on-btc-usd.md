# Paper Study Of Weekend Effect On Btc Usd

<!-- drafted by the CIOS dev queue (job #11477, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on BTC/USDT volume

Historical volume data from Kraken exchange sessions shows measurable drops in BTC/USDT activity during weekend hours. Analysis applies paper backtest routines and walk-forward stability checks to isolate session filters that avoid low-liquidity periods. Metrics track mean reversion signals, drawdown limits, and regime thresholds using only testnet replay and synthetic order books. No live orders or mainnet connections are used at any stage.

Session filters derived from these runs reduce exposure during identified weekend gaps while preserving weekday performance. Fitness scoring combines profit factor with maximum drawdown and expected shortfall penalties. All parameter tuning stays within paper risk budgets and partial-fill models. Results feed directly into krakenbot configuration for future test cycles.

The study records outcome counts and scheduler scores to guide incremental refinement. Output remains confined to documented paper artifacts and CI-verified test vectors.
