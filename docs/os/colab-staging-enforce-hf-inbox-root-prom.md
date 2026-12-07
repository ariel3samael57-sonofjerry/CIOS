# Colab Staging Enforce Hf Inbox Root Prom

<!-- drafted by the CIOS dev queue (job #3518, model tier large); merged on green CI, reported -->
## Design

Colab staging enforces HF inbox root promotion to resolve archive-only upload bypass and auto-pack supersede deadlock. The mechanism routes all staged artifacts through a central promotion gate before any root-level write occurs. This gate validates hash chains and ownership markers drawn from kernel/claim.c and kernel/colab_ingest.c patterns. Promotion occurs only after the archive bypass check confirms no direct root writes and the auto-pack supersede logic detects no conflicting pack states in the inbox tree.

The design keeps the promotion path additive. It records each decision in journal.c style lines without overwriting prior entries. On success the promoted root entry updates the last_hash field exactly once. Failures trigger a bounded retry that consults queue_monitor.c counters before escalation. All operations remain inside the freestanding C11 constraints already present in kernel sources.

This approach reduces repeated staging cycles by requiring a single verified promotion per artifact batch. It aligns with observed scheduler scores for test_vectors and M milestones by favoring deterministic, low-overhead checks over repeated local attempts. The resulting flow supports paper-only workflows while preserving the t3.micro load guard and unified diff discipline for any future kernel changes.
