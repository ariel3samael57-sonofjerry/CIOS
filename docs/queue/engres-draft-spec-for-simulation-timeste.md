# Engres Draft Spec For Simulation Timeste

<!-- drafted by the CIOS dev queue (job #10965, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for simulation timestep API

ENGRES supplies a paper-only simulation timestep API for CIOS kernel engineering tasks. The interface accepts a fixed timestep value, current state vector, and regime flag, then returns an updated state after deterministic evolution. All operations remain inside test vectors and host gates. No mainnet access, live orders, or external keys are permitted at any layer.

Implementation targets kernel/engres.c with real arithmetic logic rather than comments or placeholders. A minimal caller in the evolve module exercises the function so that existing tests fail until the change lands. The design uses the cios-model path with ordered fallbacks to gemini, groq, openrouter, and local execution only when prior stages are unavailable.

Acceptance requires passing host gate checks, green CI runs, and visible test output that demonstrates the timestep update. The resulting unified diff must apply cleanly and contain only the necessary logic additions. This keeps the document under strict length limits while satisfying the recorded success criteria for simulation components.
