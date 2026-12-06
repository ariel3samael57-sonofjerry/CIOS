# Paper Only Study Of 2026 Q2 Order Book I

<!-- drafted by the CIOS dev queue (job #2325, model tier large); merged on green CI, reported -->
## Paper-only study of 2026-Q2 order-book imbalance persistence

This study examines persistence of order-book imbalance signals drawn from archived public tick data for the second quarter of 2026. All work remains strictly paper or testnet. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The analysis pipeline invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps are unavailable. 

Archived tick records supply the sole input. Imbalance metrics are computed once per session and stored in additive drive files. Results feed into scheduled test-vector runs that track statistical decay across successive 15-minute windows. Scheduler priority favors the test_vectors milestone to keep total job count low. Every output token is reviewed for necessity before emission. 

The workflow records each outcome in the mistakes ledger to avoid repetition of prior junk patches. Only unified diffs that apply cleanly are considered. Remote model calls are retained over local shortcuts when recent replies have shown reduced quality. Final metrics include mean persistence half-life and variance across sampled instruments. All findings stay within the documented 100-to-300-word limit and use plain ASCII punctuation.
