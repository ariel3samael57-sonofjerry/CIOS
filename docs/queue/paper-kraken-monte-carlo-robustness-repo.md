# Paper Kraken Monte Carlo Robustness Repo

<!-- drafted by the CIOS dev queue (job #15777, model tier large); merged on green CI, reported -->
## Paper Kraken: Monte Carlo robustness report

This section documents a paper-only strategy study of the Kraken backtest components under Monte Carlo conditions. All work remains on testnet or simulated data with no mainnet access, real wallets, keys, or live orders permitted at any stage. The study applies the cios-model fallback sequence of gemini, groq, openrouter, and local execution to generate robustness metrics.

Core logic centers on repeated sampling of price series through the monte_carlo_robustness entry point combined with kraken_fitness evaluation. Backtest_multi_tf, paper_kraken_filter, and paper_kraken_sar routines supply the base signals. Each run records profit factor, maximum drawdown, and session-filtered returns while enforcing paper risk limits such as kelly_fraction and slope filters. Synthetic order-book replay and partial-fill models add realistic slippage without external dependencies.

Acceptance requires executable logic inside the target modules, failing tests that pass only after the measured change, and green host gate plus CI results. Evidence consists of captured test output and the exact diff that produced the improvement. The report stays within 120-300 words, uses plain ASCII, and avoids any code fences or scaffolding.
