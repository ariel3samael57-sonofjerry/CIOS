# Os Testing And Ci

<!-- drafted by the CIOS dev queue (job #488, model tier mid); merged on green CI, reported -->
## Research OS testing and CI procedures for CIOS

CIOS testing must respect the t3.micro load guard. Local inference and heavy compilation cannot run simultaneously with evolve processes. The primary strategy is to run lightweight host unit tests first. These tests verify logic in isolation without requiring a full kernel boot. This approach minimizes CPU usage and prevents timeouts on constrained hardware.

For integration testing, use QEMU with minimal memory and CPU allocations. The CI pipeline should gate on successful QEMU boots before proceeding to further checks. This ensures the kernel initializes correctly on target architectures. Since the system is paper-only, no real wallets or live trading components are involved in the test suite.

The GitHub hold until December 1, 2026, at 06:00 ET, requires all local tests to pass before any pull requests are opened. Developers must verify that their changes apply cleanly using git apply. Unified diffs must be recountable and avoid three-way merges when blobs are missing. This prevents patch application failures during the post-hold review period.

CI workflows should focus on additive changes only. Never delete or overwrite existing Drive files. Prefer changes in Skynet, Reptilian, AI lang, or SEAL modules. Python and shell scripts are reserved for bootstrapping tasks. If a required compiler or test runner is missing, classify the issue as toolchain-missing and use allowlisted installers only.

Documentation updates must follow strict formatting rules. Start with a level-two heading. Keep word counts between 100 and 450. Use plain ASCII punctuation only. Avoid code fences and tables. This ensures consistency across the documentation set. The goal is to maintain a stable, low-resource testing environment that aligns with the paper-only constraint. By adhering to these practices, the team can ensure reliable CI outcomes without exceeding hardware limits or violating security policies.
