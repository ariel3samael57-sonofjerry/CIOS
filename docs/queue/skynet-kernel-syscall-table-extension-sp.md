# Skynet Kernel Syscall Table Extension Sp

<!-- drafted by the CIOS dev queue (job #7159, model tier mid); merged on green CI, reported -->
## Skynet kernel syscall table extension spec

This document defines the requirements for extending the Skynet kernel syscall table. The implementation must reside in the kernel source tree, specifically modifying the syscall dispatch logic to support new operations. All changes must be freestanding C11 compliant. The target is paper or testnet environments only. No mainnet deployment, real wallets, or live trading keys are permitted.

The extension must include real, functional logic. Stub implementations, comment-only changes, or scaffolding diffs are rejected. The new syscall must perform a verifiable operation, such as logging a journal entry or updating a memory map. The code must integrate with existing subsystems like the journal or memory manager.

Tests are mandatory. The test suite must include a case that fails if the new syscall is absent or broken. This ensures the change is necessary and functional. The test must run in the CI environment and pass before merging.

The development process follows strict CIOS practices. Use the cios-model with the fallback chain: gemini, then groq, then openrouter, then local. If a backend times out, fail over to the next remote in the chain. Do not lengthen a single call past the configured cap.

The final patch must be a unified diff that applies cleanly with git apply. It must not contain secrets, .env files, or keys. The diff should be minimal, containing only the necessary changes. The CI pipeline must be green before merging. Evidence of success includes the test output and the diff itself. This ensures the change is verified and safe for the paper environment.
