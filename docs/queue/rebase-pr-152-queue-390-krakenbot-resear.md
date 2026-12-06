# Rebase Pr 152 Queue 390 Krakenbot Resear

<!-- drafted by the CIOS dev queue (job #1590, model tier large); merged on green CI, reported -->
## Rebase PR #152 and Fix PR #146 Static Check

PR #152 (ec2/q-390-krakenbot-research-entry-s) is green but 138 commits behind main with one conflicting file. Rebase using a hardened scratch clone with hooks disabled and no local code execution, or use the GitHub API for a server-side rebase. Resolve the single conflict by preserving the research-entry-signals intent - keep the signal-generation logic and any new telemetry fields. Push the rebased result to the same branch; do not merge.

PR #146 (ec2/q-58-wire-up-ci-step-running-mak) has a real static-check failure. Examine the check annotations to identify the exact rule violation - likely a missing header guard, an unused variable, or a signedness mismatch in the CI wiring code. Fix the issue on its branch by editing only the flagged lines, matching the existing kernel style (C11 freestanding, no stdlib). Run the static checker locally via the allowlisted toolchain before pushing.

Both branches must pass the host gate and all CI checks before any further action. If a backend times out during rebase or check runs, fail over to the next remote in the chain rather than extending the call. No secrets, no mainnet tools, no local LLM inference. Drive remains additive only.
