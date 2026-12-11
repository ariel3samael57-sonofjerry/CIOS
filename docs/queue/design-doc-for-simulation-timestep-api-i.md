# Design Doc For Simulation Timestep Api I

<!-- drafted by the CIOS dev queue (job #8081, model tier large); merged on green CI, reported -->
## Design doc for simulation timestep API in CIOS languages

This document outlines a paper-only simulation timestep API for CIOS language runtimes. The API supplies deterministic step, reset, and observe calls that advance fixed-point state machines used by evolve, paper backtest, and monte carlo modules. Each timestep records reward, turnover, and regime flags in milli-units so that multi-objective fitness functions can score outcomes without external data.

The design reuses existing structures from kernel/evolve.c and kernel/paper_fitness.c. A central timestep scheduler maintains a ring buffer of observations and exposes only read-only access to prevent mutation during evaluation. Integration points include the fitness calmar and momentum oscillators already present in the tree. All operations remain inside the freestanding C11 kernel boundary and require no host services beyond the documented test vectors.

Acceptance requires a failing test that passes only after the logic lands, followed by host gate verification and green CI. The change stays additive, uses the gemini to groq to openrouter fallback chain when model assistance is invoked, and produces evidence via test output plus the minimal unified diff. No mainnet paths, keys, or live execution are referenced.
