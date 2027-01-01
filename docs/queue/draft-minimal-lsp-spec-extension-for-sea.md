# Draft Minimal Lsp Spec Extension For Sea

<!-- drafted by the CIOS dev queue (job #7967, model tier mid); merged on green CI, reported -->
## Draft minimal LSP spec extension for SEAL syntax

This document outlines a minimal Language Server Protocol extension for the SEAL syntax within the CIOS kernel environment. The goal is to provide basic syntax highlighting and error reporting without introducing heavy dependencies. The extension targets the existing kernel source tree, specifically focusing on files that utilize SEAL constructs. It operates in a paper or testnet context only, ensuring no mainnet interactions or real wallet usage occur during development.

The core functionality includes parsing SEAL tokens and mapping them to standard LSP diagnostics. This allows developers to see immediate feedback on syntax errors within their editor. The implementation must avoid stubs or comment-only code. Instead, it requires real logic that processes input streams and generates valid LSP responses. Tests must be written to fail if the parsing logic is absent or incorrect. These tests will verify that specific SEAL constructs trigger the expected diagnostic messages.

The development process follows strict CIOS practices. Changes are applied via unified diffs that apply cleanly with git apply. The patch must include complete hunks and avoid three-way merges when blobs are missing. The solution prioritizes minimal diffs to reduce token waste and ensure efficient processing. No secrets or keys are included in the code or documentation. The host gate and CI pipeline must remain green before merging. Evidence of success includes passing test output and the specific diff showing the implemented logic. This approach ensures that the LSP extension is robust, testable, and aligned with the kernel's freestanding C11 constraints. The final artifact will be a small, focused module that integrates seamlessly with the existing CIOS toolchain.
