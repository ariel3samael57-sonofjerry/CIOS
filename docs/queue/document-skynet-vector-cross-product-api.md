# Document Skynet Vector Cross Product Api

<!-- drafted by the CIOS dev queue (job #13072, model tier large); merged on green CI, reported -->
## Document Skynet vector cross-product API contract

This section defines the language interface contract for the Skynet vector cross-product operation. The API supports engineering use on paper or testnet environments only. No mainnet activity, real wallets, keys, secrets, or live trading commands are permitted at any stage.

Implementation requires the cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. The contract specifies a single function that accepts two fixed-length vectors and returns their cross-product result as a new vector of identical length. All arithmetic uses the fixed-point routines already present in the kernel.

Acceptance demands real logic placed directly in the target file. No stubs, comment placeholders, or scaffolding changes are allowed. Tests must fail before the edit and pass after it. The host gate must report green status and CI must complete without errors. Evidence consists of captured test output together with the exact diff that produced the passing state.

The document records the precise call signature, error conditions, and expected numeric ranges. It also lists the minimum test vectors needed to verify correctness across the fallback chain. All statements remain within the documented source constraints and avoid any reference to live deployment paths.
