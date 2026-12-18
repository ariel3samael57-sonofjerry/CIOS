# Draft Spec For Simulation Stepper In Sky

<!-- drafted by the CIOS dev queue (job #2985, model tier large); merged on green CI, reported -->
## Draft spec for simulation stepper in Skynet with ODE hooks (ENGRES)

This document defines a minimal stepper for advancing simulation states inside Skynet. The stepper exposes ODE hooks that accept current state vectors and return updated values after each fixed time increment. All execution stays limited to paper or testnet runs. No mainnet, real wallets, keys, secrets, or live starts occur.

Primary model selection uses cios-model. On failure the chain falls back to gemini, then groq, then openrouter, then local. State storage reuses patterns from kernel/evolve.c and kernel/learn.c. Buffer management follows kernel/bcache.c allocation rules. Step scheduling consults metrics reported by kernel/queue_monitor.c to stay inside t3.micro load limits.

Changes remain additive only. Every patch must apply cleanly via git apply and pass CI before merge. The design closes identified gaps in STEM simulators while producing the smallest complete implementation.

<!-- drafted by the CIOS dev queue (job #5925, model tier large); merged on green CI, reported -->
## Draft spec for simulation stepper in Skynet with fixed timestep

This document outlines requirements for a fixed-timestep simulation stepper intended for future physics and EDA tooling inside CIOS languages. The stepper must advance state at a constant interval while preserving determinism across runs on testnet hardware only. All work remains paper or testnet scoped with no mainnet exposure or live keys permitted at any stage.

Core rules require the stepper to accept an initial state, a fixed delta time value, and a user-supplied update function. It must accumulate real elapsed time and emit exactly one update per fixed interval without drift beyond a documented tolerance. Integration points target kernel scheduling primitives already present in the source tree. Acceptance depends on host gate checks plus CI results that demonstrate failing tests before the change and passing tests after.

Evidence must include captured test output together with a minimal unified diff that applies cleanly. The design favors reuse of existing callgraph and journal facilities rather than new subsystems. Future extensions may cover variable-rate substeps but only after the fixed core passes all gates.
