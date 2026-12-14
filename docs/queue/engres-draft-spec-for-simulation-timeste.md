# Engres Draft Spec For Simulation Timeste

<!-- drafted by the CIOS dev queue (job #10965, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for simulation timestep API

ENGRES supplies a paper-only simulation timestep API for CIOS kernel engineering tasks. The interface accepts a fixed timestep value, current state vector, and regime flag, then returns an updated state after deterministic evolution. All operations remain inside test vectors and host gates. No mainnet access, live orders, or external keys are permitted at any layer.

Implementation targets kernel/engres.c with real arithmetic logic rather than comments or placeholders. A minimal caller in the evolve module exercises the function so that existing tests fail until the change lands. The design uses the cios-model path with ordered fallbacks to gemini, groq, openrouter, and local execution only when prior stages are unavailable.

Acceptance requires passing host gate checks, green CI runs, and visible test output that demonstrates the timestep update. The resulting unified diff must apply cleanly and contain only the necessary logic additions. This keeps the document under strict length limits while satisfying the recorded success criteria for simulation components.

<!-- drafted by the CIOS dev queue (job #11110, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for simulation timestep scheduler in CIOS languages

This document outlines paper-only research into stepping semantics for CIOS language runtimes. The scheduler advances discrete simulation timesteps using fixed-point arithmetic and regime detection drawn from existing kernel modules such as evolve.c and paper_regime.c. All operations remain confined to test vectors and synthetic data; no live execution paths are introduced.

The design calls for a single entry point that accepts a timestep count, current state vector, and regime flag. It returns the next state after applying momentum, drawdown, and fitness filters already present in fitness_drawdown.c and paper_fitness.c. Fallback model selection follows the chain cios-model, gemini, groq, openrouter, then local, with each step logged via journal.c for reproducibility.

Acceptance requires the logic to reside in the target file, accompanied by tests that fail before the change and pass after. Host gate checks and CI must report green. Evidence consists of captured test output plus the minimal unified diff that produced the result. The implementation avoids stubs, comments-only edits, or scaffolding. All work stays additive and respects the t3.micro load guard.
