## Paper Kraken: Fitness penalty for trade frequency clustering

Add scalar penalty term to fitness when trade timestamps exhibit clustering beyond threshold. Compute inter-trade deltas, apply exponential decay on runs shorter than 300s, sum into total cost. Use existing time-series buffer; no new allocations. Threshold and lambda exposed as compile-time constants only. Test vector confirms penalty rises monotonically with cluster density while isolated trades incur zero extra cost. Change limited to one new function in fitness module.
