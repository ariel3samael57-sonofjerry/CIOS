# Pr Pacer Enforce Wave Budget In Resume B

<!-- drafted by the CIOS dev queue (job #3413, model tier large); merged on green CI, reported -->
## Design

The PR pacer enforces wave budget limits inside resume_batch to prevent overcommit during batch recovery. It tracks active waves against a fixed allocation and rejects excess entries before any state change occurs. A pre-open mergeable check runs on each candidate item to confirm compatibility with the current wave set. This check examines prior merge records and rejects items that would force a new wave boundary. The approach keeps scheduler load within t3.micro limits and avoids repeated CI failures from oversized batches. All decisions remain additive and logged for later review. The design favors early rejection over later rollback. It integrates with existing claim and evolve paths without altering their core logic. Budget accounting uses simple counters updated only on successful open. Merge checks occur before any file or descriptor allocation. This ordering reduces wasted cycles on items that cannot proceed. The result improves merge success rates while respecting the documented preference for minimal, verifiable changes.
