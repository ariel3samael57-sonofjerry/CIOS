# Document Cios Journal Hook Contract For 

<!-- drafted by the CIOS dev queue (job #1482, model tier tiny); merged on green CI, reported -->
## CIOS Journal Hook Contract for Engineering Experiment Logs

The CIOS kernel journal provides a fixed-size ring buffer for structured experiment logs. The buffer is declared in kernel/journal.c as a static array of JRN_MAX lines, each holding JRN_LINE characters. Writers append entries by advancing a sequence counter modulo the ring size; readers consume by tracking their own cursor. No dynamic allocation occurs after early boot.

A hook is a function pointer registered at runtime that receives each new log line before it is committed to the ring. The hook signature accepts a constant character pointer and a length. Hooks run in the caller's context with interrupts in their current state; they must not block, allocate, or call back into the journal. Registration and deregistration are serialized by a spinlock held for the duration of the list update.

Experiment tooling uses the hook to forward lines to a userspace collector over a dedicated eventfd channel. The collector acknowledges receipt by advancing a shared sequence number; the kernel drops lines when the collector falls behind beyond a configurable threshold. This backpressure signal is visible in the journal metadata fields.

The contract guarantees in-order delivery of every line that passes the filter predicate. Lines exceeding JRN_LINE are truncated. Timestamps are added by the journal core using the monotonic tick counter. No encryption or signing is performed; the channel is local to the host.
