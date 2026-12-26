# Spec Cios Native Standard Libraries For The Whale Language

<!-- drafted by the CIOS dev queue (job #522, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Whale language

Whale standard libraries must remain safe, deterministic, and strictly within the CIOS kernel boundary. No live trading, secrets, or external network calls are permitted. The initial scope includes five core modules: collections, strings, io, errors, and time.

The collections module provides immutable lists, maps, and sets. It rejects mutable in-place modifications to prevent race conditions in concurrent contexts. The strings module offers UTF-8 validation, slicing, and formatting. It borrows Rust's zero-copy string views but rejects implicit UTF-8 assumptions, requiring explicit encoding checks.

The io module wraps kernel VFS and console primitives. It exposes read, write, and flush operations. It rejects buffered I/O by default to ensure immediate kernel visibility. The errors module defines a sealed error hierarchy. It borrows Go's error wrapping but rejects panic-based control flow, enforcing explicit result types.

The time module provides monotonic and wall-clock access. It rejects high-resolution timers that exceed the t3.micro load guard. All time operations are non-blocking.

Concurrency is handled via kernel schedulers, not language-level threads. Whale rejects shared-memory concurrency models. Instead, it uses message passing through kernel eventfd primitives. This avoids deadlocks and respects the single-core kernel constraint.

Testing utilities are minimal. They provide assertion macros and test runners that integrate with the kernel journal. Logging uses the kernel journal directly, avoiding user-space buffers.

Modules are loaded via the kernel ELF loader. No dynamic linking is supported. All libraries are statically linked into the Whale runtime. This ensures deterministic startup and avoids memory fragmentation.

The design prioritizes safety over performance. No unsafe blocks are allowed. All memory access is bounds-checked. The standard library must compile with the cios-cc compiler without external dependencies.

This scope excludes parsing, logging, and advanced concurrency features. Those will be added in later phases after core stability is verified. The goal is a minimal, auditable foundation that aligns with CIOS kernel constraints.
