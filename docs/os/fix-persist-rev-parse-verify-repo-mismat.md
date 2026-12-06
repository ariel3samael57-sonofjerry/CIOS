# Fix Persist Rev Parse Verify Repo Mismat

<!-- drafted by the CIOS dev queue (job #2591, model tier mid); merged on green CI, reported -->
## Design for Fix persist rev-parse verify repo mismatch + requeue-on-persist-failure

The design centers on adding a verification step inside the persist path that runs git rev-parse on the current HEAD and compares it against the recorded commit for the active job record. When a mismatch is detected the routine aborts the write, marks the job state as inconsistent, and returns control to the scheduler without altering on-disk files. The scheduler then places the job back into the pending queue with an incremented retry counter and a short delay. This approach keeps the drive contents additive and prevents partial or divergent state from being committed. All operations remain inside the existing job and claim modules so that no new file formats or external tools are introduced. Error paths are exercised only on the failure case, preserving the minimal token budget for successful runs. The change is isolated to a single conditional block that can be reviewed and applied as a unified diff.
