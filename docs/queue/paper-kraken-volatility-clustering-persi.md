# Paper Kraken Volatility Clustering Persi

<!-- drafted by the CIOS dev queue (job #11419, model tier large); merged on green CI, reported -->
## Paper Kraken: Volatility clustering persistence study 2025-2026

This paper-only study measures volatility clustering persistence across 2025-2026 regimes inside the CIOS kernel. It runs exclusively on testnet or simulated data with no mainnet access, no wallets, and no live orders. The workflow invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution when needed. Core logic draws from existing kernel components that compute Hurst exponents, walk-forward stability, and regime filters. Real functions replace any prior stubs so that unit tests now fail without the added persistence checks. Host gate verification and full CI runs must both pass before merge. Evidence consists of captured test output plus the exact unified diff that introduced the changes. All steps stay within the documented paper constraints and respect load limits on the target hardware. The resulting document records only verified outcomes from the 198 logged jobs.
