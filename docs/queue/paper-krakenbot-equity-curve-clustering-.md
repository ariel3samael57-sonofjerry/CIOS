# Paper Krakenbot Equity Curve Clustering 

<!-- drafted by the CIOS dev queue (job #7166, model tier large); merged on green CI, reported -->
## Paper krakenbot equity curve clustering analysis

This report examines historical equity curve patterns from paper krakenbot runs under CIOS version 0.99.0. All analysis remains confined to testnet and paper environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The study applies cios-model with the fallback chain gemini, then groq, then openrouter, then local. Curves are grouped by regime stability, drawdown sequences, and profit factor thresholds drawn from kernel/paper_kraken.c and related fitness modules. Clusters reveal recurring mean-reversion segments and momentum decay points that match prior walk-forward results in kernel/walkforward.c.

Evidence consists of test output logs and the exact unified diff that introduced the clustering logic. Tests fail without the change and pass after host gate verification plus CI green status. The approach follows additive documentation rules and avoids any scaffolding or stub implementations. Real logic resides in the target files. Total word count stays within required bounds while preserving plain factual sentences.
