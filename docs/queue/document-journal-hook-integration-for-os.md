# Document Journal Hook Integration For Os

<!-- drafted by the CIOS dev queue (job #14519, model tier large); merged on green CI, reported -->
## Document journal hook integration for OS scheduler

This paper design note outlines scheduler integration with the journal subsystem for CIOS version 0.99.0. Kernel sources reside in kernel/. The scheduler logic appears in kernel/sched.c while journal functions reside in kernel/journal.c. The goal is to record scheduler events such as job dispatch, completion, and regime switches through existing journal calls without introducing new files or altering unrelated modules.

Integration occurs at defined points inside the scheduler where run_one and batch status checks already execute. Journal entries capture fixed-point fitness values, drawdown metrics, and walk-forward session results from supporting modules such as kernel/paper_fitness.c and kernel/walkforward.c. All activity remains restricted to paper or testnet contexts; no mainnet paths, wallet operations, or live orders are referenced.

The change supplies concrete logging statements that tests can verify by absence of expected journal output when the hook is removed. Host gate checks and CI must pass with green status before merge. Evidence consists of test logs confirming journal records plus the minimal unified diff that adds the calls. The approach follows additive-only updates and avoids any scaffolding or comment-only placeholders. Total scope stays within the documented 198 job outcomes and observed success rates for scheduler-related kinds.
