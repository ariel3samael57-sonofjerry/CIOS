# Write Simulation Stepper Api Spec For Sk

<!-- drafted by the CIOS dev queue (job #9476, model tier mid); merged on green CI, reported -->
## Write simulation stepper API spec for Skynet

The Skynet write simulation stepper provides deterministic, step-by-step execution of state transitions for paper and testnet environments. It exposes three core primitives: step_init, step_execute, and step_verify. The step_init function loads the initial state snapshot and validates the environment configuration, ensuring no mainnet endpoints or real wallet keys are present. The step_execute function processes a single transaction or state change, applying the logic to the in-memory state without committing to persistent storage. This allows for immediate rollback if validation fails. The step_verify function checks the resulting state against expected invariants, such as balance conservation and permission checks.

The API enforces strict isolation. All operations run in a sandboxed context where external network calls are mocked. The system rejects any input containing live trading parameters or secret material. If a backend timeout occurs during simulation, the stepper fails over to the next model in the chain, moving from Gemini to Groq, then OpenRouter, and finally to local inference. This prevents single-point-of-failure delays.

Acceptance criteria require that the stepper logic resides in the target kernel module, not in external scripts. Unit tests must fail if the stepper is bypassed or if state mutations occur without verification. The CI pipeline runs these tests on every commit, ensuring the simulation remains deterministic and safe. Evidence of success includes passing test logs and the unified diff showing the implementation of the three primitives. This approach ensures that all write operations are fully simulated and verified before any potential deployment, maintaining the integrity of the paper and testnet environments.
