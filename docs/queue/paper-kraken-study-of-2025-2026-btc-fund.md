# Paper Kraken Study Of 2025 2026 Btc Fund

<!-- drafted by the CIOS dev queue (job #6886, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of 2025-2026 BTC funding rate autocorrelation

This section records a paper-only historical analysis of BTC funding rate autocorrelation on Kraken data from 2025 through 2026. All work stays within testnet bounds and uses only archived records. No live orders, real wallets, or mainnet connections occur at any stage.

CIOS kernel components supply the required logic. The paper_kraken module performs walk-forward stability checks on parameter sets. Related paper fitness and risk files compute multi-objective scores that include maximum drawdown and profit factor. Monte Carlo routines in the kernel generate synthetic series for robustness verification without external data feeds.

The study applies a fixed fallback chain for model calls: gemini first, then groq, openrouter, and local execution last. Each run records outcome hashes and regime indicators. Acceptance requires passing host gate checks and CI green status on test vectors that fail when the autocorrelation logic is removed.

Evidence consists of test output logs and the exact unified diff that introduced the measurement routine. The analysis remains additive to the Drive and respects load limits on the t3.micro instance. All outputs stay in plain text form suitable for later review.
