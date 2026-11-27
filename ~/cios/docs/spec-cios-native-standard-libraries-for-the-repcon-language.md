# Spec Cios Native Standard Libraries For The Repcon Language

<!-- drafted by the CIOS dev queue (job #512, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Repcon language

This specification defines the initial CIOS-native standard libraries for the Repcon language, located under /root/cios/languages. The design prioritizes safety, determinism, and minimal footprint, aligning with the kernel's freestanding C11 constraints. No live trading, secrets, or external network ports are permitted.

The first library, repcon.collections, provides immutable lists and maps. It borrows the structural simplicity of Rust's Vec and HashMap but rejects dynamic resizing to prevent heap fragmentation in the kernel context. All collections are fixed-size at compile time.

The repcon.strings module handles ASCII-only text processing. It rejects Unicode normalization to save memory, mirroring the kernel's 8x8 font limitations. String operations are pure functions with no side effects.

For I/O, repcon.io wraps the existing VFS and console drivers. It exposes read and write primitives that map directly to kernel syscall interfaces. No buffering is implemented to ensure immediate visibility in the journal.

Concurrency is handled by repcon.tasks, which uses the kernel's scheduler. It rejects thread-local storage and mutexes, relying instead on message passing via the eventfd mechanism. This ensures deterministic execution order.

Error handling uses repcon.errors, a simple result type. It borrows the Ok/Err pattern from Rust but rejects panics. All errors are explicit and must be handled by the caller.

Time management is provided by repcon.time, using the PIT for coarse-grained ticks. It rejects high-resolution timers to avoid interrupt overhead.

Parsing is limited to repcon.parse, supporting only integer and boolean literals. Complex parsing is deferred to user-space tools.

Testing uses repcon.test, which integrates with the kernel's test harness. It rejects mocking frameworks, requiring direct interaction with kernel services.

Logging is handled by repcon.log, which writes to the journal. It rejects structured logging to keep the binary size small.

Modules are managed by repcon.mod, which loads pre-compiled Repcon objects. It rejects dynamic linking to maintain security boundaries.

All libraries must pass CI before merging. No secrets or keys are included in the source. The scope is strictly paper and testnet only.
