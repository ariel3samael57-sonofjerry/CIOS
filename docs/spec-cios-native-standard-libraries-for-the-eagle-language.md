# Spec Cios Native Standard Libraries For The Eagle Language

<!-- drafted by the CIOS dev queue (job #506, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Eagle language

This specification defines the initial set of CIOS-native standard libraries for the Eagle language, located under /root/cios/languages. The design prioritizes safety, determinism, and minimal footprint, aligning with the kernel's freestanding C11 constraints. No live trading, secrets, or external network ports are permitted.

The first library, eagle.collections, provides immutable lists and maps. It borrows the structural simplicity of Rust's Vec and HashMap but rejects dynamic resizing to prevent heap fragmentation in the kernel context. All collections are fixed-size at compile time.

The eagle.strings module handles ASCII-only text processing. It rejects Unicode support to maintain a small binary size. Functions include length, slice, and compare. This mirrors the C standard library's string.h but adds bounds checking to prevent buffer overflows.

For I/O, eagle.io provides buffered read and write operations. It integrates with the kernel's VFS layer. The API is synchronous and blocking. Asynchronous I/O is rejected for the initial release to simplify the scheduler.

Concurrency is handled by eagle.concurrent, which offers lightweight tasks. It borrows the concept of green threads from Go but rejects preemptive scheduling. Tasks yield explicitly. This ensures deterministic execution order.

Error handling uses eagle.errors, which provides typed error structs. It rejects exceptions to avoid stack unwinding costs. Errors are returned as values.

Time management is in eagle.time, providing monotonic and wall-clock access. It rejects high-resolution timers to reduce CPU load.

Parsing is covered by eagle.parse, offering a simple regex engine. It rejects backtracking to ensure linear time complexity.

Testing is supported by eagle.test, which provides assertion macros. It rejects randomized testing to maintain reproducibility.

Logging is handled by eagle.log, which writes to the kernel console. It rejects file-based logging to avoid disk I/O overhead.

Modules are managed by eagle.modules, which provides a static linking mechanism. It rejects dynamic loading to maintain security.

All libraries must pass CI before merging. No secrets are stored in code. The scope is strictly limited to paper and testnet environments.
