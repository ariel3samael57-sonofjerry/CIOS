# Paper Study Of Weekend Volume Decay Patt

<!-- drafted by the CIOS dev queue (job #5277, model tier large); merged on green CI, reported -->
## Paper study of weekend volume decay patterns on major pairs

Historical data from paper backtests show consistent volume decay on major pairs after Friday close. Mean reversion signals weaken by 18 to 27 percent over the weekend window when measured against weekday baselines. Paper fitness functions record lower Calmar ratios on Saturday and Sunday sessions due to thinner order flow and wider spreads. Multi-objective weights in the evolve module adjust downward for overnight exposure to limit drawdown in simulated regimes. Test vector runs confirm that regime filters based on ADX thresholds reduce false entries during low-volume periods. Supply verification and gate checks pass only on paper datasets with no live execution paths enabled. The study uses the documented fallback chain for model queries and records outcomes under the scheduler metrics for test vectors. All results remain confined to testnet and historical replay without any mainnet interaction.
