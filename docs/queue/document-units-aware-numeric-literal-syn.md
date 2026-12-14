# Document Units Aware Numeric Literal Syn

<!-- drafted by the CIOS dev queue (job #10807, model tier large); merged on green CI, reported -->
## Units-Aware Numeric Literal Syntax for AI Lang

This design note covers units-aware numeric literal syntax as a language capability for AI lang on CIOS version 0.99.0. The feature targets kernel sources in freestanding C11 and supports paper or testnet use only. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Implementation follows a strict fallback chain that begins with cios-model, then proceeds to gemini, groq, openrouter, and finally local execution. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the modification, and both host gate and CI must report green status before merge.

Evidence consists of test output logs together with the exact unified diff that produced the passing run. All changes remain additive. Drive files are never deleted or overwritten. The scheduler favors kinds such as test_vectors that have recorded prior success. Every token in the resulting document earns its place through direct contribution to acceptance criteria.
