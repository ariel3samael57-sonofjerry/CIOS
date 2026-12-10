# Draft Spec For Discrete Event Simulation

<!-- drafted by the CIOS dev queue (job #4257, model tier large); merged on green CI, reported -->
## Draft spec for discrete-event simulation stepper in AI lang

The draft spec defines a paper-only discrete-event simulation stepper for the CIOS engineering toolkit. It runs exclusively under cios-model with the fallback chain gemini then groq then openrouter then local. The stepper advances events from kernel/sched.c and kernel/queue_monitor.c structures using only existing freestanding C11 sources in kernel/. All design choices remain additive and respect the t3.micro load guard. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. The plan favors the smallest complete solution that passes CI before any local commit. Changes target test_vectors first to reach the recorded high score of 0.57. Unified diffs must apply cleanly with git apply and avoid three-way merges on missing blobs. The stepper integrates with kernel/evolve.c and kernel/claim.c for job outcome logging while staying within the 198 recorded runs and four successes. Every token and sentence earns its place by supporting verifiable paper backtesting only.

<!-- drafted by the CIOS dev queue (job #6682, model tier large); merged on green CI, reported -->
## Draft spec for discrete-event simulation stepper in AI lang (ENGRES simulation)

This research document names the simulation capability ENGRES discrete-event stepper. The stepper advances events in strict time order using a priority queue for scheduled actions and state transitions. All work remains restricted to paper and testnet environments with no mainnet access, live orders, or external keys permitted at any stage.

Implementation targets the cios-model with explicit fallback order gemini, groq, openrouter, then local execution. Real logic must reside inside the target file rather than comments or placeholder structures. Acceptance requires tests that fail on the prior version, pass after the change, and satisfy host gate plus CI checks. Evidence consists of captured test output together with the exact diff that produced the result.

The design keeps event records minimal and reuses existing kernel structures for time and queue management. No additional runtime dependencies are introduced. The stepper supports deterministic replay for validation runs only.
