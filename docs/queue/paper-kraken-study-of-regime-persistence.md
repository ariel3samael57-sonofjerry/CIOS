# Paper Kraken Study Of Regime Persistence

<!-- drafted by the CIOS dev queue (job #8420, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of regime persistence in volatility clusters

This paper-only research slice examines regime persistence inside volatility clusters using CIOS kernel components. The work stays restricted to testnet and simulated data with no mainnet access, real wallets, keys, or live orders. Analysis draws on paper_regime.c, walk_regime.c, and related fitness modules to measure how volatility states endure across sequential windows. The cios-model runs under the ordered fallback chain of gemini, groq, openrouter, and local execution to ensure consistent inference without external dependencies.

Real logic replaces any prior stubs so that tests fail cleanly when the change is absent. Host gate verification and full CI runs must both pass before acceptance. Evidence consists of test output logs plus the exact unified diff that produced the update. The document records only additive changes that satisfy the load guard and avoid redundant calls. All steps follow the recorded success pattern of test_vectors over other job kinds.
