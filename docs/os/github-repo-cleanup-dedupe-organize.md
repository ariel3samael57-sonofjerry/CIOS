# Github Repo Cleanup Dedupe Organize

<!-- drafted by the CIOS dev queue (job #16280, model tier mid); merged on green CI, reported -->
## Design
The design for GitHub repo cleanup centers on systematic deduplication of kernel sources while preserving all functional logic. Multiple files implement overlapping paper backtesting, risk sizing, and walkforward routines. The plan identifies exact duplicates by content hash and call graph, then merges them into single authoritative modules under kernel/. Retained files receive updated includes and exports so that every prior caller continues to work without modification. 

Redundant stubs and empty placeholders are removed only after verification that no build target or test depends on them. Directory layout is reorganized into clear groups for drivers, paper evaluation, and core services. All changes are applied through additive patches that keep history intact. CI workflows run the full test suite on each step, requiring green status before any merge. Host gate checks confirm that no secrets or live credentials enter the tree. The resulting structure reduces total line count while maintaining identical behavior for every supported architecture.
