# Draft Hardware Interfacing Stub Spec For

<!-- drafted by the CIOS dev queue (job #6883, model tier mid); merged on green CI, reported -->
## Draft hardware interfacing stub spec for CIOS languages

This document outlines the specification for hardware interfacing stubs within the CIOS kernel, targeting future EDA features. All work remains strictly on paper or testnet. No mainnet operations, real wallets, keys, or secrets are involved. The model chain uses cios-model with fallbacks to gemini, groq, openrouter, and local.

The spec defines minimal, freestanding C11 interfaces for hardware abstraction layers. These stubs must contain real logic, not just comments or scaffolding. Each stub must be verifiable by tests that fail without the implementation. The host gate and CI must pass before merging.

Key requirements include:
1. Clear function signatures for hardware access.
2. Error handling for invalid hardware states.
3. Integration with the existing VFS and syscall layers.
4. Documentation of expected inputs and outputs.

Evidence for acceptance includes test output and the unified diff showing the change. The diff must apply cleanly with git apply. No 3-way merges when blobs are missing. Hunks must be complete and recountable.

The spec avoids redundant code and prose. Every token must earn its place. Minimal diffs are preferred. No blind retries; diagnose failures before re-answering. The smallest complete solution is the goal. Extra code or cycles are defects.

This approach ensures that hardware interfacing is robust, testable, and aligned with CIOS development practices. The focus is on better code, not faulty code that wastes resources. The spec supports the evolution of CIOS languages while maintaining strict security and operational boundaries.
