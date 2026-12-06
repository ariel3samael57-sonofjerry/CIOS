# Phase Now Borg Language Chain Borg Children Built Out 418 438 The Queue Now Buil

<!-- drafted by the CIOS dev queue (job #537, model tier mid); merged on green CI, reported -->
## Phase now: Borg language chain - Borg children built out (#418-438)

The current objective is to stabilize the Borg language chain by completing the build-out for children #418 through #438. The queue now recognizes Borg as a primary build target, with jobs currently pending or split under the BORG milestone. This phase focuses on ensuring that each child job executes reliably without introducing regressions to the core kernel or existing CIOS components.

To achieve this safely, we will implement a strict testable next step. First, we will isolate the Borg build environment to prevent resource contention with the t3.micro load guard. We will not run local LLM inference alongside evolve processes. Second, we will define clear success criteria for each child job, ensuring that outputs are verifiable and deterministic. We will use the existing test_vectors framework to validate Borg outputs, as this category has shown the highest scheduler success rate.

We will avoid any changes to mainnet, real wallets, or live trading. All operations remain in paper trading mode. We will not push, open a PR, or merge before 2026-12-01 06:00 ET. This timeline allows for thorough review and ensures that any issues are caught before integration.

The plan emphasizes additive changes only. We will not delete or overwrite existing Drive files. Any new documentation or test artifacts will be added to the existing structure. We will respect the unified diff format for any code changes, ensuring that patches apply cleanly with git apply. We will avoid 3-way merges when blobs are missing to prevent conflicts.

By following these guidelines, we ensure that the Borg language chain is built out in a controlled and predictable manner. This approach minimizes risk and maximizes the likelihood of successful job completion. We will monitor job outcomes closely, leveraging the logged data to identify and address any recurring failures. The goal is to achieve a stable and reliable build process for Borg children, setting the stage for future expansion and integration.
