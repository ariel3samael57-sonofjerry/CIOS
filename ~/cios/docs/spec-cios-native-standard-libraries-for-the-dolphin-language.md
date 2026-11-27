# Spec Cios Native Standard Libraries For The Dolphin Language

<!-- drafted by the CIOS dev queue (job #505, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Dolphin language

The Dolphin runtime on CIOS will expose a minimal but extensible set of native libraries that map directly to kernel services. Each library is a top-level module under **/root/cios/languages/dolphin/std** and is declared in the language manifest as `native`. The initial collection follows the research categories and respects CIOS constraints (no live networking, no secret handling, no external ports).

* **collections** - `list`, `map`, `set`. Provide fixed-capacity containers backed by the kernel heap (`heap.c`). API mirrors Rust's slice methods (push, pop, get) but without generic specialization; type safety is enforced by Dolphin's static typing.

* **strings** - `utf8`. Immutable string type with `len`, `slice`, `concat`, and `format` that uses the kernel printf (`console.c`). Borrow formatting ideas from Go's `fmt` but reject variadic C-style macros.

* **io** - `console`, `file`. `console.read`, `console.write` wrap the VGA console driver; `file.open`, `read`, `write`, `close` map to the VFS (`vfs.c`). No raw device access is exposed.

* **concurrency** - `task`, `channel`. Lightweight cooperative tasks built on the kernel scheduler (`sched.c`). Channels are bounded queues; the design follows Go's CSP model while avoiding pre-emptive threads.

* **error** - `result`. A generic `Result<T, E>` type with `ok`, `err`, and `unwrap`. Errors are simple enums; stack traces are omitted to keep the kernel footprint low.

* **time** - `clock`. Functions `now`, `sleep_ms` use the PIT driver (`pit.c`). No timezone handling.

* **parsing** - `json`. Minimal JSON parser that reads from `io.file` and produces native Dolphin structures; it excludes streaming and schema validation.

* **testing** - `assert`. Compile-time assertions and a runtime `test` runner that logs via the kernel logger (`panic.c`). No external test harness.

* **logging** - `log`. Levels `debug`, `info`, `warn`, `error` forward to `kernel_panic` for fatal messages and to the console for others.

* **modules** - `import`. Native modules are discovered via the VFS and loaded at startup; dynamic loading is prohibited.

Libraries borrow ergonomics from Rust and Go where they fit the kernel's static, low-overhead model, and they reject features that require dynamic linking, JIT, or external services. This scope ensures safe, build-only growth until the next release cycle.
