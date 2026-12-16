# Write Seal Vs Skynet Integration Test Pl

<!-- drafted by the CIOS dev queue (job #14613, model tier large); merged on green CI, reported -->
## Write SEAL vs Skynet integration test plan

This design verification document outlines a paper-only test plan for SEAL versus Skynet integration in CIOS 0.99.0. All work remains on testnet with no mainnet access, real wallets, keys, or live orders. The plan uses cios-model under the fallback chain gemini then groq then openrouter then local. 

The test verifies real logic insertion in kernel/evolve.c and kernel/scheduler paths. Acceptance requires that tests fail without the change, host gate passes, and CI reports green. Evidence consists of captured test output plus the exact unified diff that produced the result. 

The plan selects mid-remote model calls to avoid local inference load on t3.micro. It limits scope to additive Drive entries only. Each step records job outcome, applies the patch via git apply after hunk recount, and confirms no stubs or scaffolding remain in the target. 

Verification runs walkforward and fitness checks on synthetic data. Failures trigger diagnosis before any retry. The resulting document stays between 120 and 300 words, uses plain ASCII, and contains no code fences.
