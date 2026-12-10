# Seal Document Stdlib Contract For Simula

<!-- drafted by the CIOS dev queue (job #6484, model tier large); merged on green CI, reported -->
## SEAL: Document stdlib contract for simulation event queue

This design note specifies the stdlib contract for the simulation event queue used by engineering applications in CIOS. The contract defines queue creation, event submission, subscriber registration, and ordered dispatch under fixed memory limits. All operations remain paper or testnet only. No mainnet activity, real wallets, keys, or live trading occurs at any stage.

Implementation uses cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the modification and pass after it. Host gate checks and CI must both report green. Evidence consists of captured test output together with the exact unified diff that produced the result.

The queue interface exposes create, push, pop, and subscribe calls that operate on sequence numbers. Dispatch respects priority and prevents duplicate delivery. Memory accounting stays inside the existing heap allocator. Changes follow additive drive rules and apply cleanly through git apply. Mid-tier remote selection occurs before any local fallback when prior attempts produced unusable output.
