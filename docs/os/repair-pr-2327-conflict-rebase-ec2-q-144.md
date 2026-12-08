# Repair Pr 2327 Conflict Rebase Ec2 Q 144

<!-- drafted by the CIOS dev queue (job #3788, model tier large); merged on green CI, reported -->
## Design
The repair targets PR 2327 conflict on branch ec2/q-1447-storage-st2-tests-docs-for-cios-hf-trans. Rebase occurs onto main after confirming all prior commits remain additive. De-graft steps isolate any inflated objects before the final push. Kernel port 2327 supplies the per-thread TSS RSP0 change and stays limited to its single-line scope. CI must reach green status on every re-landing attempt. Only workflow or dependency files receive edits when required. No mainnet assets or live credentials enter any commit. The process favors remote mid-point verification over local shortcuts. Each step records outcome counts to update the scheduler ledger. Final merge waits for test vectors and build jobs to pass without exception. This sequence keeps the tree clean and respects load limits on the runner.
