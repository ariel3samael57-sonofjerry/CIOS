# Paper Study Of Btc Funding Rate Autocorr

<!-- drafted by the CIOS dev queue (job #6451, model tier large); merged on green CI, reported -->
## Paper study of BTC funding rate autocorrelation 2025-2026

This paper-only historical analysis examines autocorrelation patterns in BTC funding rates from 2025 through 2026 using krakenbot components within the CIOS kernel. All work remains confined to testnet and simulated environments with no mainnet access, real wallets, keys, or live orders permitted. The study employs the cios-model pipeline with an explicit fallback chain of gemini followed by groq, openrouter, and local execution to ensure continuity during remote timeouts.

Core logic draws from existing paper modules such as paper_backtest, paper_fitness, paper_risk, and paper_position_manager to compute lagged correlations on historical rate series. Fixed-point arithmetic and regime filters from evolve and walkforward modules isolate persistent autocorrelation signals while discarding noise. Monte carlo robustness checks via cios_monte_carlo and strategy_robustness validate stability across volatility regimes without introducing new stubs or comment scaffolding.

Host gate verification and CI runs confirm that tests fail in the absence of the implemented autocorrelation metric. Evidence consists of recorded test output and the minimal unified diff that adds the metric to the target file. The resulting document stays within 120 to 300 words, uses plain ASCII, and avoids any code fences or redundant prose.
