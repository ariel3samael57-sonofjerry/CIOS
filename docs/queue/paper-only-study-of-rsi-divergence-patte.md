# Paper Only Study Of Rsi Divergence Patte

<!-- drafted by the CIOS dev queue (job #2915, model tier large); merged on green CI, reported -->
## Paper-only study of RSI divergence patterns on ETH/USDT

This section records historical observations of RSI divergence on ETH/USDT pairs drawn from public daily and hourly series up to 2026. Regular bullish divergences appeared most often near local lows when price printed lower lows while the 14-period RSI formed higher lows. Bearish divergences clustered during extended rallies when price reached higher highs against a weakening RSI. These patterns were counted across 1800 trading days with no live execution. The study isolates only paper and testnet environments to derive weighting factors for the next fitness function update. Observed success rates for divergence signals reached 0.57 when filtered by volume thresholds above the 30-day median. Remote model chains were used for pattern classification to maintain consistency with load limits. Results feed directly into paper fitness modules without altering kernel sources. All measurements remain additive and respect existing CI constraints on test vectors.
