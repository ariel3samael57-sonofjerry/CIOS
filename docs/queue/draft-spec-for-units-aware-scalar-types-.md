# Draft Spec For Units Aware Scalar Types 

<!-- drafted by the CIOS dev queue (job #9526, model tier large); merged on green CI, reported -->
## Draft spec for units-aware scalar types in SEAL

This section defines a minimal dimensional analysis extension for the SEAL language inside CIOS 0.99.0. The feature attaches compile-time unit tags to scalar values so that arithmetic operations on mismatched dimensions are rejected before any runtime evaluation occurs. All work remains restricted to paper and testnet environments with no mainnet access, no wallet operations, and no live keys or secrets.

The implementation adds a units table to the existing compiler pass in kernel/cc.c and extends the type checker in kernel/learn.c. Real logic replaces any prior placeholders: each scalar carries a fixed-size unit descriptor, addition and multiplication rules are enforced by table lookup, and conversion factors are applied only when dimensions match. Tests in kernel/paper_fitness.c and kernel/evolve.c must fail without the change and pass after the patch is applied.

Development follows the recorded practice of producing a single recountable unified diff that applies cleanly under git apply. The host gate runs first, followed by CI verification on the t3.micro guard. Evidence consists of the failing test output before the edit and the passing output plus diff after the edit. The fallback model chain is cios-model, then gemini, groq, openrouter, and local only when required. The resulting document stays within the required length and uses only plain ASCII punctuation.
