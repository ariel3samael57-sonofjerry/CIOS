# Paper Kraken Historical Volatility Clust

<!-- drafted by the CIOS dev queue (job #6569, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical volatility clustering report on ETH pairs

This paper-only report examines historical volatility clustering patterns on ETH pairs inside the CIOS 0.99.0 kernel. All work stays within testnet boundaries and uses the paper_kraken and paper_risk modules for simulation. No mainnet connections, real wallets, or live orders appear at any point.

The analysis applies fixed-point fitness calculations and regime detection routines drawn from paper_fitness and paper_regime sources. Historical sequences feed into monte_carlo robustness checks that run entirely on local data. Clustering results highlight repeated high-volatility intervals separated by calmer periods, consistent with the mean-reversion logic present in synth_mean_reversion.

Output generation follows the documented fallback chain through cios-model instances. Evidence consists of test runs that pass only after the relevant paper modules receive their updates, together with host gate confirmation and green CI status. The complete record remains additive and confined to documentation files.
