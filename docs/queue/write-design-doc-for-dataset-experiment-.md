# Write Design Doc For Dataset Experiment 

<!-- drafted by the CIOS dev queue (job #6149, model tier large); merged on green CI, reported -->
## Design for Dataset Experiment Tooling in SEAL

This section defines research tooling for dataset experiments inside SEAL. The capability centers on controlled generation and validation of test vectors using paper or testnet data only. No mainnet activity, real wallets, keys, secrets, or live orders are permitted at any stage.

Tooling invokes cios-model through a strict fallback chain of gemini, then groq, then openrouter, then local execution. Each call remains bounded and records outcome, latency, and hash for audit. Real logic resides in the target module rather than stubs or comments. Tests must fail without the implemented change and pass after it. Host gate checks plus full CI must report green before merge.

Evidence consists of captured test output plus the exact unified diff that produced the result. All changes stay additive. The design avoids redundant paths and ensures every token and step earns its place by direct contribution to verifiable experiment runs.
