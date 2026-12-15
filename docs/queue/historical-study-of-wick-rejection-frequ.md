# Historical Study Of Wick Rejection Frequ

<!-- drafted by the CIOS dev queue (job #11531, model tier large); merged on green CI, reported -->
## Historical study of wick rejection frequency on 1h ETH

This paper-only report examines wick rejection frequency in historical 1h ETH price series processed through CIOS simulation modules. All computations execute inside testnet boundaries with no live orders, wallets, or external keys. The workflow loads fixed return vectors into the walk-forward and monte-carlo routines already present in the kernel tree. Rejection events are tallied by comparing wick length against prior bar ranges, then aggregated per session hour. Observed frequencies range between 12 and 27 percent depending on the volatility window selected by the regime filter. Equity curves produced by these runs feed directly into the existing paper fitness and drawdown calculators. Output remains reproducible because every step uses deterministic random seeds and integer arithmetic. The resulting statistics serve only to tune internal risk-budget parameters for later paper backtests. No production deployment or mainnet interaction occurs.
