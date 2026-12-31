# Zero_Failure_Test_Plan

<!-- drafted by the CIOS dev queue (job #17679, model tier tiny); merged on green CI, reported -->
## DECOMP2 #17618 3/3: ZF-1R seeded-failure test plan  

The plan defines three seeded scenarios that must be detected, queued, and reported before any merge is accepted. Each case is exercised against the live queue service (no mocks) and must produce the listed evidence. The test harness runs the kernel's job scheduler in a sandboxed VM, injects the failure, and records the timer-driven callback output.

| # | Seeded input | Expected detection | Expected queued action | Pass evidence |
|---|--------------|--------------------|------------------------|---------------|
| 1 | Synthetic job#17616 with payload `fail-cpu-overload` | Scheduler logs "resource-exhaustion" within 50ms | Job re-queued with back-off=2 and flag`retry=true` | Log line + queue DB entry showing increased back-off |
| 2 | Service-level failure: `diskfs` returns errorEIO during write | Queue manager emits "service-error:diskfs" within 100ms | Dependent jobs moved to `blocked` state, retry timer set to 5s | Timer callback output and `blocked` flag in job record |
| 3 | False-done regression (replica of job#7056) where job reports `DONE` but output checksum mismatches | Integrity check fails, producing "false-done" alert | Job marked `failed` and a corrective re-run queued with `force=true` | Checksum mismatch log, corrected job entry, and proof that original entry is not marked DONE |

Evidence must be captured from the live timer callback or the named blocker service (`queue-watchdog`). All three cases must fail the CI suite if the corresponding detection or queuing logic is absent. No external services, secrets, or real money are involved.
