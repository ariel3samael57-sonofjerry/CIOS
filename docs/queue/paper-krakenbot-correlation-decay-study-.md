# Paper Krakenbot Correlation Decay Study 

<!-- drafted by the CIOS dev queue (job #7238, model tier large); merged on green CI, reported -->
## Paper krakenbot: correlation decay study across regimes

This section documents a simulated historical analysis of correlation decay in paper krakenbot strategies across market regimes. All work remains confined to testnet and paper environments with no mainnet activity, real wallets, keys, or live orders. The study employs cios-model via the fallback chain of gemini, groq, openrouter, and local execution to generate regime-specific decay metrics from kernel/paper_kraken.c and related paper backtest modules.

Analysis draws on existing paper fitness, regime, and walkforward components to measure how pairwise correlations erode under volatility shifts. Real logic updates target the decay computation path so that tests fail without the change. Host gate verification plus CI green status serve as acceptance gates, with evidence limited to test output logs and the minimal unified diff that introduces the update.

The approach stays additive, respects t3.micro load limits, and avoids any scaffolding or comment-only modifications. Results feed into multi-objective fitness evaluation for regime-aware position sizing in paper only.
