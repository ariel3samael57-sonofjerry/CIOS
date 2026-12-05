# Repair Pr 710 Symbol Shadowing Send Coap

<!-- drafted by the CIOS dev queue (job #2044, model tier large); merged on green CI, reported -->
## Repair PR #710 symbol shadowing: send_coap + on_task duplicates

The rebase sweep on 2026-12-05 skipped PR #710 because duplicate definitions for send_coap in borg/iot/coap.py and on_task in borg/iot/scheduler.py would shadow existing symbols. These overlaps intersect Borg repairs #1881 and #1882. Coordination across the three jobs is required before any merge proceeds. 

The plan calls for deliberate rename or merge of the conflicting functions, followed by targeted tests that confirm no shadowing remains and that all prior behaviors stay intact. A hardened rebase onto main will follow only after CI reports green on the combined changes. 

All steps stay additive and respect the load guard. The resulting patch must apply cleanly without three-way merges. This sequence avoids repeated failures seen in prior junk patches and keeps the total diff minimal while preserving kernel stability across arches.
