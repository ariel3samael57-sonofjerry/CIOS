# Document Ai Lang Type Checker Interval R

<!-- drafted by the CIOS dev queue (job #14023, model tier large); merged on green CI, reported -->
## Document AI lang type checker interval rules

This section defines interval rules for the AI lang type checker in CIOS version 0.99.0. The checker operates only on paper or testnet workloads. It rejects any path that touches mainnet, real wallets, keys, or live orders. The implementation uses cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are not accepted. Tests must fail without the change and pass after it. Host gate and CI must both report green before merge. Evidence consists of captured test output plus the exact unified diff that produced the result. All changes remain additive. No Drive files are deleted or overwritten. The t3.micro load guard is respected at every step. Scheduler metrics favor test_vectors and milestone tasks that demonstrate measurable progress. Every sentence in the resulting document earns its place by stating a verifiable constraint or acceptance criterion.
