# Ai Lang Draft Units Dimensional Analysis

<!-- drafted by the CIOS dev queue (job #11550, model tier large); merged on green CI, reported -->
## AI lang: draft units/dimensional analysis type checker spec

This section outlines a type checker for units and dimensional analysis within AI lang simulations running on the CIOS kernel. The checker enforces consistent physical and financial units across expressions to reduce simulation errors on paper or testnet workloads. Research uses the cios-model with fallback to gemini, then groq, then openrouter, then local inference only. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Core logic tracks base dimensions such as length, time, mass, and currency through static analysis of kernel data flows. Operations receive automatic validation before execution in components like evolve.c or paper_fitness.c. Mismatches trigger compile-time rejection rather than runtime faults. Integration targets existing dimensional stubs in engres.c and fee_gate.c, replacing them with executable checks that exercise real type propagation.

Test vectors confirm failure on mismatched units and success after the logic addition. Host gate verification plus CI green status serve as acceptance criteria. Evidence consists of test output logs paired with the minimal unified diff that introduces the checker. The design stays additive, respects load limits on t3.micro instances, and avoids any scaffolding or comment-only changes.
