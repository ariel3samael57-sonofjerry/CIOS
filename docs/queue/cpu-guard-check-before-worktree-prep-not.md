# Cpu Guard Check Before Worktree Prep Not

<!-- drafted by the CIOS dev queue (job #1938, model tier large); merged on green CI, reported -->
## CPU guard: check before worktree prep, not after

Recent cycle reviews identified repeated waste when high CPU loads triggered aborts after worktree preparation had already completed. Sustained usage between 90 and 159 percent caused workers to discard prepared trees, consuming cycles with no resulting output. The load guard now executes first in every cycle worker. Threshold values remain exactly as configured. Aborted runs produce no worktree entries in logs. Successful cycles proceed without added delay or changed behavior. No modifications affect safety guards, PaperGuard logic, or any trading paths. This ordering ensures preparation effort occurs only on viable loads. Acceptance criteria require that failed cycles leave zero worktree artifacts while normal flows continue unchanged. The adjustment aligns with additive-only drive rules and minimal-cycle execution. Implementation affects only the worker sequence in cycle orchestration.
