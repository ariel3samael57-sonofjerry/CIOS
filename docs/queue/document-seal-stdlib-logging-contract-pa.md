# Document Seal Stdlib Logging Contract Pa

<!-- drafted by the CIOS dev queue (job #12142, model tier large); merged on green CI, reported -->
## Document SEAL stdlib logging contract part B

This section records the SEAL stdlib logging contract for kernel integration. All activity remains restricted to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live orders are permitted at any stage. The implementation uses cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the applied change. Host gate checks and full CI must both pass before merge. Evidence consists of captured test output together with the exact unified diff that produced the result. Changes follow additive drive rules and unified diff format that applies cleanly via git apply. Only verified paths are recorded. The contract enforces minimal token use and single-pass correctness on every update.
