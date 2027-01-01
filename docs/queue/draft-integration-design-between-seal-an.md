# Draft Integration Design Between Seal An

<!-- drafted by the CIOS dev queue (job #17510, model tier mid); merged on green CI, reported -->
## [requeue #8883] Draft integration design between SEAL and Skynet for ENGRES

This document outlines the integration path for ENGRES dimensional checks between SEAL and Skynet. The original branch is missing, so this draft re-establishes the design based on current source paths. The primary target is kernel/engres.c, which currently contains a minimal dimensional check stub. The integration requires replacing this stub with real logic that validates dimensional consistency across SEAL and Skynet data structures.

The design mandates that ENGRES checks operate within the existing kernel context without introducing new dependencies. The validation logic must verify that dimensional parameters match between the two subsystems before any data exchange occurs. This prevents silent failures due to mismatched dimensions in paper or testnet environments.

Tests must be added to the existing test suite to verify that the new logic fails when dimensional mismatches are introduced. These tests ensure that the change is not a stub but contains functional validation logic. The host gate and CI pipeline must pass with these new tests included.

The implementation follows the no-waste principle by keeping the diff minimal and focused solely on the dimensional check logic. No new files are created; only kernel/engres.c and the corresponding test file are modified. The patch must apply cleanly with git apply without requiring 3-way merges.

All changes remain within paper and testnet boundaries. No mainnet operations, real wallets, or live trading are involved. The design ensures that ENGRES checks are robust and verifiable, providing clear evidence of correctness through test output and the applied diff. This approach aligns with CIOS development practices by prioritizing real logic over scaffolding and ensuring that every change is backed by failing tests that pass after the modification.
