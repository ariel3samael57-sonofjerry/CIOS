# Correlation Matrix Study Across Major Pa

<!-- drafted by the CIOS dev queue (job #2153, model tier large); merged on green CI, reported -->
## Correlation-matrix study across major pairs for paper strategy selection

This section outlines a statistical history analysis to support paper strategy selection inside CIOS. The study computes correlation matrices from historical price series of major trading pairs. Only paper or testnet data sources are used. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The workflow begins with cios-model. If that path returns unusable output the chain falls back first to gemini, then groq, then openrouter, and finally a local instance. Each step records input size, token count, and result quality so later runs can prune low-value calls. Output is restricted to plain numeric matrices and summary statistics. No executable code or configuration files are emitted.

Analysis focuses on pairwise coefficients, rolling windows, and drawdown-adjusted scores. Results feed directly into the existing paper fitness module without altering kernel sources. All artifacts remain additive in the designated queue directory. The approach favors the smallest complete matrix that still covers the required pairs, avoiding redundant recomputation on unchanged data.
