# Paper Kraken Volatility Regime Transitio

<!-- drafted by the CIOS dev queue (job #5165, model tier large); merged on green CI, reported -->
## Paper Kraken: Volatility regime transition matrix report

This paper study examines historical volatility regime transitions using only testnet and paper data sources. The analysis draws from recorded market patterns to build a transition matrix that tracks shifts between low, medium, and high volatility states. Kernel module paper_regime supplies the ADX threshold function that classifies each regime on the basis of average directional index values. Evolve_mut records the resulting regime sequences for later fitness evaluation.

All computations remain confined to simulated environments. No live orders, real wallets, or mainnet connections are involved at any stage. The study applies the cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution to ensure consistent matrix generation even when remote endpoints vary. Output matrices list observed transition probabilities derived from prior paper backtests.

Results show that medium-to-high volatility transitions occur most frequently after sustained ADX readings above the configured threshold. Low-to-medium shifts appear more stable across the sampled periods. These counts feed directly into downstream risk-budget and walk-forward routines without altering any production kernel paths. The report remains strictly additive to the existing documentation set.
