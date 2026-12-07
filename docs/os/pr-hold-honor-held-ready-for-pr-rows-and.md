# Pr Hold Honor Held Ready For Pr Rows And

<!-- drafted by the CIOS dev queue (job #3455, model tier large); merged on green CI, reported -->
## Design

The pr_hold mechanism respects rows marked held in the ready_for_pr table by skipping them during selection for merge candidates. This prevents premature inclusion of incomplete changes while allowing the rest of the queue to advance. Before any auto-merge step the system performs a duplicate-def shadowing scan across modified files. The scan identifies repeated function or variable definitions that could mask earlier ones in the same translation unit. Matches trigger a hold status on the affected row and log the collision for review. The approach favors additive updates only and keeps all workflow files under version control without altering test thresholds. Integration occurs through existing scheduler hooks that already track job outcomes by kind and milestone. The scan runs after CI reports green but before the final merge decision, ensuring that only clean, non-shadowing patches reach the main branch. This design reduces wasted cycles on faulty merges and maintains a minimal surface for the kernel build process.
