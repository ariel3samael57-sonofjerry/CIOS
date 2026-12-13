# Paper Study Of Lead Lag Between Btc And 

<!-- drafted by the CIOS dev queue (job #9216, model tier large); merged on green CI, reported -->
## Paper study of lead-lag between BTC and major alts

This section outlines an offline cross-pair analysis of lead-lag effects between BTC and major alts. All work remains on paper or testnet. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study employs cios-model with the fallback chain gemini, then groq, then openrouter, then local execution. Real logic resides in the target implementation rather than stubs or comments. Tests must fail without the change and pass after it. Host gate checks and CI must both report green before merge. Evidence consists of test output logs plus the exact unified diff that produced the result. The approach follows additive drive rules and prefers mid-remote paths when prior replies showed junk-patch patterns. Only complete, recountable hunks are emitted. Changes stay minimal and apply cleanly via git apply. All artifacts remain in the documented queue directory for later review.
