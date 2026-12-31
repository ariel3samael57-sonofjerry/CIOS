# Draft Interface Spec Between Journal And

<!-- drafted by the CIOS dev queue (job #17443, model tier mid); merged on green CI, reported -->
## [requeue #8667] Draft interface spec between journal and logging in Skynet

The journal subsystem provides a ring-buffered event log with timestamped entries. The logging subsystem consumes journal records and routes them to console, serial, or persistent storage. The interface consists of three functions: `cios_journal_log` appends a message with implicit timestamp and severity; `syscall_journal_log` exposes the same path to user space with explicit timestamp and context; `journal_flush` forces pending records to sinks. Severity levels are debug, info, warn, error, panic. The journal ring holds 256 entries; overflow drops oldest non-panic records. Sinks register via `journal_register_sink` with a callback matching `void (*sink)(const struct journal_entry *)`. The panic handler calls `journal_flush` before halt. No dynamic allocation occurs after early init. All paths are freestanding C11 and interrupt-safe. Paper and testnet only; no mainnet keys or live deployment.
