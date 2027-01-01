# Choose Ai Lang 1 1 0 Release Gate

<!-- drafted by the CIOS dev queue (job #8403, model tier mid); merged on green CI, reported -->
## Choose AI lang 1.1.0 release gate

The 1.1.0 release gate requires explicit approval from Ariel for closed-loop promotion. This decision must be based on completed research and a formal report, not automated defaults. All operations remain strictly within paper or testnet environments. Mainnet deployment, real wallet usage, live trading, and secret exposure are prohibited. The system must utilize the cios-model with a defined fallback chain: gemini, then groq, then openrouter, and finally local inference.

Acceptance criteria demand real, functional logic in the target module. Stubs, comment-only changes, or scaffolding diffs are rejected. The patch must include tests that fail without the change, proving the logic is active. Both the host gate and CI pipeline must report green status before approval. Evidence consists of the test output and the unified diff showing the specific changes.

To avoid junk patches, the document must start with a level-two heading, stay between 100 and 450 words, use plain ASCII punctuation, and avoid code fences. If a backend times out, the system fails over to the next remote in the chain rather than extending the call duration. This prevents timeout errors and ensures reliable execution. The plan prioritizes a mid remote over a rushed local path if the last reply was invalid. This approach minimizes waste and ensures every token earns its place. The goal is a minimal, complete solution that passes all checks without redundant cycles. This gate ensures that only verified, functional code progresses to the next stage. It enforces strict adherence to the no-waste principle and token honesty. The process is binding and must be followed exactly. No exceptions are made for convenience or speed. The integrity of the release depends on this rigorous validation.
