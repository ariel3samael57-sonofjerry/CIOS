# Document Cios Journal Hook Contract For 

<!-- drafted by the CIOS dev queue (job #1482, model tier tiny); merged on green CI, reported -->
## CIOS Journal Hook Contract for Engineering Experiment Logs

The CIOS kernel journal provides a fixed-size ring buffer for structured experiment logs. The buffer is declared in kernel/journal.c as a static array of JRN_MAX lines, each holding JRN_LINE characters. Writers append entries by advancing a sequence counter modulo the ring size; readers consume by tracking their own cursor. No dynamic allocation occurs after early boot.

A hook is a function pointer registered at runtime that receives each new log line before it is committed to the ring. The hook signature accepts a constant character pointer and a length. Hooks run in the caller's context with interrupts in their current state; they must not block, allocate, or call back into the journal. Registration and deregistration are serialized by a spinlock held for the duration of the list update.

Experiment tooling uses the hook to forward lines to a userspace collector over a dedicated eventfd channel. The collector acknowledges receipt by advancing a shared sequence number; the kernel drops lines when the collector falls behind beyond a configurable threshold. This backpressure signal is visible in the journal metadata fields.

The contract guarantees in-order delivery of every line that passes the filter predicate. Lines exceeding JRN_LINE are truncated. Timestamps are added by the journal core using the monotonic tick counter. No encryption or signing is performed; the channel is local to the host.

<!-- drafted by the CIOS dev queue (job #3320, model tier large); merged on green CI, reported -->
## CIOS Journal Hook Contract for Reptilian

The CIOS journal hook contract defines a stable interface between the kernel journal layer and Reptilian language runtimes. It allows Reptilian agents to register observers on journal lines without direct memory access or privileged calls. Registration occurs through a single entry point that returns a sequence token. Subsequent reads use that token to fetch new entries in order. The contract guarantees at-least-once delivery within the current boot session and provides a bounded ring buffer view. All operations remain in freestanding C11 and respect the existing static line storage in journal.c. Reptilian implementations must fall back through cios-model, gemini, groq, openrouter, and local paths when any remote endpoint is unavailable. Hooks are additive only. No deletion or overwrite of prior journal content is permitted. The interface is restricted to paper and testnet environments. No mainnet activity, live wallets, or external keys are involved. Observers receive plain text lines and must handle their own parsing. Error paths return a negative token value and leave the ring unchanged. This contract supports scheduled evaluation jobs while keeping total output size minimal and avoiding redundant calls.
