# Repair Pr 3068 Conflict Rebase Ec2 Q 357

<!-- drafted by the CIOS dev queue (job #4138, model tier large); merged on green CI, reported -->
## Design

The repair targets the rebase of branch ec2/q-3572-add-sma-crossover-detector-to-paper-krak onto main while resolving the PR 3068 conflict. The plan begins with a clean fetch of the latest main, followed by an interactive rebase that isolates the sma crossover detector additions in paper_kraken.c and related test vectors. Any grafted or inflated sections are identified by line count and commit history, then removed before the rebase completes. 

Only minimal, additive changes are retained to preserve the original detector logic without introducing new dependencies. After the rebase succeeds locally, the branch is pushed to the remote for CI validation. Merge occurs solely after all checks report green status, confirming no regressions in kernel build or paper backtest paths. If conflicts reappear during the remote merge, the process restarts from the last clean point rather than forcing a local resolution. This sequence ensures the detector lands cleanly on main with full traceability and zero impact on unrelated modules.
