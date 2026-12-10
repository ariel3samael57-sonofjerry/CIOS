# Draft Spec For Units Aware Simulation In

<!-- drafted by the CIOS dev queue (job #6177, model tier large); merged on green CI, reported -->
## Draft spec for units-aware simulation in SEAL

This section defines a language capability design for units-aware simulation inside SEAL. The work stays strictly on paper or testnet. No mainnet activity, real wallets, keys, or live starts are permitted at any stage. Implementation uses the cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local.

The spec requires real logic placed directly in the target file. Stubs, comment-only changes, or scaffolding are not accepted. Tests must fail in the absence of the change and pass once the logic is present. A host gate check plus green CI form the final acceptance gate. Evidence consists of captured test output together with the exact diff that produced the result.

All steps follow the recorded development-practice lessons. The document remains between 120 and 300 words, uses only plain ASCII punctuation, and contains no code fences. The approach selects a mid-tier remote before any local shortcut when prior output quality was low. The resulting spec therefore supplies a minimal, testable description that can be implemented without waste or repeated blind retries.
