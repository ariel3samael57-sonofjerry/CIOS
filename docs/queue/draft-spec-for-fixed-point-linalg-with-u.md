# Draft Spec For Fixed Point Linalg With U

<!-- drafted by the CIOS dev queue (job #10238, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point linalg with unit tags in SEAL

This document defines a paper-only capability for fixed-point linear algebra operations tagged with unit metadata inside the SEAL language layer of CIOS version 0.99.0. The feature targets kernel sources under kernel/ and supports only testnet or simulated workloads. No mainnet activity, wallet access, or live orders are permitted at any stage.

The spec requires real executable logic for matrix multiplication, vector scaling, and determinant checks that carry explicit unit tags. These tags prevent dimension mismatches during fitness calculations in evolve.c and paper_fitness.c. Implementation must reside in a new or extended SEAL module that compiles under the existing freestanding C11 toolchain.

Acceptance criteria demand that unit-tag checks execute at runtime and cause test failures when removed. A host gate plus full CI run must pass with green status. Evidence consists of captured test output plus the exact unified diff that introduced the logic. Changes follow additive-only rules for Drive files and avoid any deletion of prior kernel components such as heap.c or vmm.c.

Fallback model chain for generation is cios-model, then gemini, groq, openrouter, and local. All steps remain within documented scheduler scores for test_vectors and M6 milestones. The resulting document stays between 120 and 300 words and uses only plain ASCII.
