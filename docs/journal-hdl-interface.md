## Journal to HDL Backend Interface

The Skynet journal in `kernel/journal.c` and `kernel/syscall_journal.c` provides a ring-buffered event log via `cios_journal_log` and the weak `syscall_journal_log` hook. Events are stored in the fixed-size ring `struct obs_event ring[OBS_RING]` defined in `kernel/observe.c`. Each entry captures a vector, error code, and monotonic timestamp.

The HDL exporter in `kernel/hdl_exporter.c` emits gate-level timing descriptions for AI-language hardware targets. It currently operates independently of the journal subsystem.

To connect these subsystems for formal verification and timing analysis, the following interface is required:

1. A stable binary layout for `obs_event` exposed through a versioned header so the HDL backend can parse events without kernel coupling.
2. A drain function `journal_drain_hdl(void (*emit)(const struct obs_event *))` that iterates the ring without locking, allowing the HDL backend to consume events at its own pace.
3. A sequence number in each `obs_event` so the HDL backend can detect gaps in the event stream.
4. A feature flag `CONFIG_JOURNAL_HDL_EXPORT` to exclude the drain path from minimal builds.

Tests must verify that events written through `cios_journal_log` appear in the HDL stream with correct ordering and timestamps, and that the drain function is a no-op when the flag is disabled. Implementation resides in a new `kernel/journal_hdl.c` compiled only when the flag is set.
