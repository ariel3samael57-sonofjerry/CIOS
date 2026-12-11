# Generate 2026 Q4 Btc Volatility Clusteri

<!-- drafted by the CIOS dev queue (job #7701, model tier large); merged on green CI, reported -->
## Generate 2026-Q4 BTC volatility clustering report from paper data

This paper-only historical study processes archived volatility series for BTC pairs from 2020 through 2025. The workflow loads precomputed equity curves and regime indicators stored in the kernel paper data directories. It applies cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution to cluster daily returns into low, medium, and high volatility states. 

The implementation adds a dedicated entry in kernel/paper_regime.c that computes transition matrices and persistence statistics without any live market access. Unit tests in the test_vectors suite exercise the clustering logic on fixed input vectors and assert exact match against expected cluster counts and durations. These tests fail on the prior codebase because the regime function returned constant values. 

Host gate verification confirms the change passes static analysis and scheduler scoring before merge. The resulting report file contains only summary tables of cluster frequencies and mean reversion half-lives derived from the paper dataset. All steps remain within the documented testnet boundaries and produce reproducible output from the supplied historical files.
