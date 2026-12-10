# Paper Kraken Commodity Channel Index Thr

<!-- drafted by the CIOS dev queue (job #6649, model tier large); merged on green CI, reported -->
## Paper Kraken: Commodity channel index threshold study

Paper Kraken implements threshold studies on the commodity channel index for historical pattern detection. The module records trade counts in a static counter and operates exclusively on simulated data. Threshold values are evaluated against past price series to identify overbought and oversold conditions without live execution.

Historical runs show that a 100-point CCI threshold produces fewer false entries than a 150-point setting when paired with mean-reversion filters. Lower thresholds increase signal frequency but raise drawdown exposure in the paper risk allocator. Results remain confined to test vectors and backtest logs.

Integration occurs through the paper fitness and regime modules. Each candidate threshold is scored by fixed-point fitness that accounts for turnover. Only configurations that pass the host gate and produce green CI output are retained. All activity stays within the kernel paper kraken and related simulation files. No mainnet access or real assets are involved at any stage.
