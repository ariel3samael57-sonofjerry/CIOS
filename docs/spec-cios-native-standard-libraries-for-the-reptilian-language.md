# Spec Cios Native Standard Libraries For The Reptilian Language

<!-- drafted by the CIOS dev queue (job #513, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Reptilian language

The Reptilian runtime on CIOS will expose a small, orthogonal set of native libraries that map directly to the kernel's existing services. Each library is a module under **/root/cios/languages/reptilian/std** and is loaded by the interpreter at start-up.

* **reptilian.collection** - Provides generic containers built on the kernel heap. Types: `Array<T>`, `Map<K,V>`, `Set<T>`. API includes `new`, `len`, `push`, `pop`, `insert`, `remove`, `has`. Borrow iteration semantics from Rust's iterator trait but reject mutable aliasing; all mutations require exclusive ownership.

* **reptilian.string** - Thin wrapper around the kernel's UTF-8 buffer utilities. Functions: `from_bytes`, `to_bytes`, `len`, `concat`, `slice`, `find`. Adopt Go-style immutable strings; reject in-place byte mutation to avoid race conditions.

* **reptilian.io** - Synchronous file and console I/O using the VFS. Exposes `open(path, mode)`, `read(fd, buf)`, `write(fd, buf)`, `close(fd)`, and `println`. Errors are returned as a `Result<T, IOError>` type; no exception throwing.

* **reptilian.time** - Access to the PIT and RTC. Functions: `now() -> Timestamp`, `sleep(duration)`, `timer(callback, interval)`. Concurrency model follows async-await style; callbacks run on the kernel scheduler without pre-emptive threads.

* **reptilian.error** - Defines the `Result` and `Option` monads, plus a hierarchy of error structs (`IOError`, `ParseError`, `NetworkError`). Borrow naming from Rust, reject unchecked exceptions.

* **reptilian.logging** - Simple structured logger that writes to the console and optional kernel log buffer. API: `log(level, message)`, `debug`, `info`, `warn`, `error`. Levels map to kernel log severity.

* **reptilian.test** - Minimal unit-test harness that registers test functions and reports pass/fail via the kernel panic interface. Functions: `assert_eq`, `assert_true`, `run_all`. No external test runner required.

These libraries stay within the kernel's safe scope: they avoid live networking beyond the built-in virtio drivers, never touch secret material, and rely only on existing kernel services. Future extensions may add `reptilian.concurrent` for channels and `reptilian.parse` for combinator parsers, but the initial set keeps the Reptilian language lightweight and fully compatible with CIOS-native development practices.
