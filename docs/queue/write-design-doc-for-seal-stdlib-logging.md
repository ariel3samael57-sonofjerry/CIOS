# Write Design Doc For Seal Stdlib Logging

<!-- drafted by the CIOS dev queue (job #14169, model tier large); merged on green CI, reported -->
## SEAL Stdlib Logging Hook Design

This design addresses addition of a logging hook to the SEAL stdlib within the CIOS kernel. The hook supplies structured output for job outcomes and fitness metrics during paper or testnet runs only. Integration follows the contract that bars mainnet access, real wallets, keys, secrets, or live trading. The implementation selects cios-model first, with fallback to gemini, groq, openrouter, and local execution when needed.

Real logic resides in the target module rather than stubs or comments. Tests must fail before the change and pass after, confirming host gate and CI results stay green. Evidence consists of captured test output paired with the exact unified diff that applies cleanly.

The plan keeps every token minimal, avoids redundant calls, and ensures the patch remains small enough to apply without three-way merges. Changes stay additive in the appropriate kernel area and respect load limits on the test hardware. No files outside the documented sources are referenced.
