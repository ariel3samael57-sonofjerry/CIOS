# Draft Spec For Vectorized Simulation Loo

<!-- drafted by the CIOS dev queue (job #8041, model tier large); merged on green CI, reported -->
## Draft spec for vectorized simulation loop in Skynet

This paper-only engineering research design targets a vectorized simulation loop inside the Skynet evolve path. The loop processes fixed-point fitness batches drawn from kernel/evolve.c and kernel/paper_fitness.c data structures. It replaces scalar iteration with portable SIMD-style accumulation that respects the t3.micro load guard and existing free-list heap.

The design uses cios-model with the fallback chain gemini then groq then openrouter then local. All runs remain on test vectors or synthetic replay data. No mainnet, wallets, keys, or live orders are referenced.

Acceptance requires real logic inserted into the target file, not stubs or comments. Tests must fail without the change and pass after it. Host gate plus CI must both report green before any merge. Evidence consists of failing test output followed by the exact unified diff that restores passage.

The spec limits scope to additive changes only. It records scheduler scores for kind test_vectors and milestone M6. Implementation follows the recorded 198 job outcomes and avoids the 193 recent junk-patch patterns by staying under 300 words and using plain ASCII only.
