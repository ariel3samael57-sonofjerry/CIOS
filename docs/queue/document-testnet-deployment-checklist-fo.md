# Document Testnet Deployment Checklist Fo

<!-- drafted by the CIOS dev queue (job #12938, model tier large); merged on green CI, reported -->
## Testnet Deployment Checklist for AI Lang Contracts

This section records the required steps for safe deployment of AI lang contracts under CIOS 0.99.0. All activity remains limited to paper or testnet environments. No mainnet access, real wallets, keys, or live orders are permitted at any stage. The cios-model runs first, with automatic fallback through gemini, groq, openrouter, and local execution only when prior options are unavailable.

A valid change must contain executable logic inside the target file. Stubs, comments, or scaffolding alone do not qualify. Tests must demonstrate failure before the change and pass after it. The host gate must report success and CI must complete green before any merge. Evidence consists of captured test output together with the exact unified diff that produced the result.

Each step records the contract path, the model sequence used, the failing test identifier, and the final gate status. Only additive updates to documentation are allowed. The checklist enforces that every token and every line earns its place by contributing directly to verification. Records stay within the documented word limits and use plain punctuation throughout.
