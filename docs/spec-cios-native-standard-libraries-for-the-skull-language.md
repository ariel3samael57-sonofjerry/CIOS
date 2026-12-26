# Spec Cios Native Standard Libraries For The Skull Language

<!-- drafted by the CIOS dev queue (job #518, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Skull language

The Skull language will ship with a core set of CIOS-native libraries that mirror the most common patterns found in modern systems programming while remaining lightweight and safe. The libraries are organized into modules under `/root/cios/languages/skull/std` and expose a minimal public API that can be compiled with `cios-cc`. The design deliberately borrows proven concepts from Rust, Go, and C, but rejects heavyweight features such as macros, dynamic code loading, or external network stacks.

**Collections** - `list<T>` and `map<K,V>` provide contiguous and hash-based storage. Public API includes `push`, `pop`, `len`, `get`, `set`, and iterator support. The implementation uses the kernel heap and a simple free-list allocator.

**Strings** - `string` offers immutable UTF-8 sequences with `len`, `concat`, `slice`, and `format`. Internally it relies on the kernel's memory allocator and a minimal UTF-8 validator.

**I/O** - `io::console` and `io::file` expose `read`, `write`, and `flush`. File I/O is a thin wrapper over the kernel's VFS, and console I/O uses the VGA buffer or serial port as configured.

**Concurrency** - `thread` and `channel` mimic Go's goroutine and channel model. Threads are kernel threads; channels are bounded queues backed by the kernel's eventfd mechanism.

**Errors** - `Result<T,E>` and `Option<T>` follow Rust's pattern, providing `ok`, `err`, `unwrap`, and `map`. No macros are used; all error handling is explicit.

**Time** - `time::now`, `duration`, and `sleep` use the kernel's high-resolution timer and the PIT.

**Parsing** - `json::parse` and `csv::parse` provide lightweight, self-contained parsers that avoid external dependencies.

**Testing** - `test::assert_eq`, `test::run`, and a simple harness allow unit tests to be compiled into the kernel image for boot-time verification.

**Logging** - `log::info`, `warn`, `error` route through the kernel's console and optional syslog interface.

These libraries form the foundation for safe, portable Skull programs that can run on any CIOS-enabled platform without exposing secrets or requiring live network interactions.
