# Write Ai Lang Vesting Template Generator

<!-- drafted by the CIOS dev queue (job #7551, model tier tiny); merged on green CI, reported -->
## Write AI lang vesting template generator spec

This document defines the requirements for a vesting template generator within the CIOS kernel. The system operates strictly on paper or testnet environments. Mainnet deployment, real wallet integration, and live trading are prohibited. No secrets or private keys may be stored or transmitted. The generator must produce valid smart contract templates using the CIOS AI language.

The implementation must contain real logic. Stub functions, comment-only placeholders, or scaffolding diffs are unacceptable. The code must execute meaningful vesting calculations and state transitions. Tests must be written to fail if the generator logic is missing or incorrect. These tests verify that the generated templates adhere to the specified vesting schedules and lock-up periods.

The build process requires a host gate to ensure the environment is safe. Continuous integration must pass all checks before merging. Evidence of success includes passing test output and the unified diff showing the new logic. The diff must apply cleanly using git apply without requiring three-way merges.

The model selection follows a strict fallback chain. The primary backend is cios-model. If it fails, the system attempts gemini, then groq, then openrouter, and finally local inference. If a backend times out, the system immediately fails over to the next remote in the chain. It does not extend the timeout for a single call. This prevents resource exhaustion and ensures responsiveness.

The output must be minimal and precise. Every token in the generated template must serve a functional purpose. Redundant code or verbose comments are defects. The generator should produce the smallest complete solution that satisfies the vesting requirements. This approach reduces complexity and improves reliability.

Developers must respect the t3.micro load guard. Local LLM inference must not run concurrently with the evolve process. This prevents system overload and maintains stability. The generator should be lightweight and efficient. It should not consume excessive memory or CPU resources.

The final artifact is a set of testnet-ready templates. These templates can be deployed to test networks for validation. They must not be used for live transactions. The documentation must clearly state these restrictions. Users must understand that this is a development tool only.

This spec ensures that the vesting generator is secure, efficient, and compliant with CIOS development practices. It prioritizes correctness over speed. It avoids common pitfalls such as junk patches and timeouts. The result is a robust tool for creating vesting contracts in a safe environment.
