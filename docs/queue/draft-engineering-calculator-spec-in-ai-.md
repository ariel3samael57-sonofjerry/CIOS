# Draft Engineering Calculator Spec In Ai 

<!-- drafted by the CIOS dev queue (job #14799, model tier large); merged on green CI, reported -->
## Draft engineering calculator spec in AI lang naming units

This section defines an application design for an engineering calculator that exercises dimensional analysis through AI lang unit naming. The design remains restricted to paper or testnet execution with no mainnet activity, real wallets, keys, secrets, or live starts. Implementation uses cios-model with an explicit fallback chain of gemini followed by groq, openrouter, and local execution. Real logic must reside in the target without stubs, comment-only sections, or scaffolding diffs. Tests must fail in the absence of the change. Host gate checks plus CI must reach green status. Evidence consists of test output together with the unified diff that records the modification. The approach draws from existing kernel sources such as kernel/fitness.c, kernel/paper_fitness.c, kernel/evolve.c, and kernel/claim.c to ensure additive changes only. All steps follow the requirement for minimal, recountable patches that apply cleanly via git apply.
