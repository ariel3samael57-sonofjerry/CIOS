# Spec Cios Native Standard Libraries For The Shark Language

<!-- drafted by the CIOS dev queue (job #517, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Shark language  

The Shark runtime on CIOS will expose a minimal but extensible set of native libraries that map directly to kernel services. Each library is a top-level module under **/root/cios/languages/shark/std** and is declared in the language manifest as `pub mod <name>`.  

* **collections** - `array`, `list`, `map`, `set`. Types are thin wrappers around the kernel heap (`heap.c`) with deterministic allocation and a simple iterator protocol. Borrow the generic API style of Rust (e.g., `push`, `pop`, `insert`, `remove`) but reject ownership-tracking macros; Shark will rely on explicit `free` calls to stay compatible with CIOS-C11 memory rules.  

* **strings** - `str`, `utf8`. Provide immutable slices (`&str`) and a mutable builder (`String`). Borrow the ergonomics of Go's `strings` package for concatenation (`+`) and formatting (`fmt`) but omit Unicode normalization utilities to keep the kernel footprint small.  

* **io** - `stdin`, `stdout`, `stderr`, `file`. Wrap the kernel console (`console.c`) and block device interfaces (`virtio_blk.c`). Expose `read`, `write`, `seek` and a simple `println!` macro. Reject asynchronous file descriptors; all I/O is blocking as required by the freestanding environment.  

* **concurrency** - `thread`, `mutex`, `condvar`. Map to the scheduler (`sched.c`) and spin-lock primitives. Adopt the lightweight spawn syntax of Swift (`spawn { ... }`) but do not implement futures or async/await until a dedicated runtime is added.  

* **error** - `Result<T,E>` and `Option<T>`. Follow the algebraic pattern of Rust for explicit error propagation; discard exception-style stack unwinding because the kernel uses `exception_handler` for fatal faults only.  

* **time** - `Instant`, `Duration`, `sleep`. Use the PIT driver (`pit.c`) for millisecond granularity. No calendar or timezone support is provided.  

* **parsing** - `lexer`, `parser`. Provide a minimal combinator library inspired by Haskell's `Parsec`, sufficient for configuration files; omit complex grammar generators.  

* **testing** - `assert`, `expect`. Simple compile-time assertions and runtime test harness that logs to the kernel console; no external test runner.  

* **logging** - `log`. Levels `debug`, `info`, `warn`, `error` routed to the kernel logger; reject file-based log rotation.  

* **modules** - `import`, `export`. Static linking only; dynamic loading is disallowed in the current CIOS boot model.  

These libraries give Shark a coherent, safe standard library while respecting CIOS constraints: no live networking beyond the built-in drivers, no secret handling, and no reliance on external toolchains beyond the allowed C11 compiler.
