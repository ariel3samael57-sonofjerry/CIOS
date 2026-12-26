# Spec Cios Native Standard Libraries For The Sea Horse Language

<!-- drafted by the CIOS dev queue (job #515, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Sea Horse language  

The Sea Horse runtime on CIOS will start with a minimal yet extensible set of native libraries that map directly onto the kernel services already present in `kernel/`. Each library is a separate module under `/root/cios/languages/sea_horse/std/` and exposes a small, well-documented public API.  

- **collections** - module `sh.collections` provides growable arrays (`Vec<T>`), hash maps (`HashMap<K,V>`) and linked lists. Implementation reuses the kernel heap (`kernel/heap.c`) and avoids GC; all containers are explicit-ownership. Borrow the iterator design from Rust but reject implicit borrowing; iteration returns immutable slices.  

- **strings** - module `sh.str` offers UTF-8 owned strings (`String`) and immutable string slices (`&str`). Construction uses the kernel allocator; formatting follows a subset of C's `printf` syntax, avoiding locale-dependent features.  

- **io** - module `sh.io` defines `Reader`, `Writer` traits and concrete types for the console (`Console`), virtual block devices (`BlockDev`) and network sockets (`TcpStream`, `UdpSocket`). It maps to `kernel/console.c`, `kernel/virtio_blk.c`, and `kernel/virtio_net.c`. No asynchronous I/O; all calls are blocking to keep the kernel simple.  

- **concurrency** - module `sh.sync` supplies lightweight mutexes (`Mutex<T>`) and channels (`Chan<T>`). The underlying primitives use the kernel spin-lock and eventfd (`kernel/eventfd.c`). Reject pre-emptive threads; Sea Horse runs on the cooperative scheduler in `kernel/sched.c`.  

- **error** - module `sh.error` defines a single `Result<T,E>` type with a small hierarchy of error enums (IO, Parse, Net). It mirrors Go's error handling style but keeps the enum closed for safety.  

- **time** - module `sh.time` exposes `Instant`, `Duration` and a monotonic clock via the PIT driver (`kernel/pit.c`). No timezone or calendar support at this stage.  

- **parsing** - module `sh.parse` provides a combinator library (`Parser<T>`) built on top of `sh.str`. It adopts the functional style of Haskell's Parsec but limits recursion depth to avoid stack overflow.  

- **testing** - module `sh.test` offers `assert_eq!`, `assert!` macros and a simple test runner that registers functions via a static array. Results are printed to the console; no external test harness is required.  

- **logging** - module `sh.log` implements leveled logging (`debug`, `info`, `warn`, `error`) that writes to the kernel console and optionally to a ring buffer in RAM.  

- **modules** - module `sh.mod` defines a minimal import system that loads compiled Sea Horse bytecode from the VFS (`kernel/vfs.c`). Dynamic linking is disallowed; all modules are statically linked at boot.  

These libraries give Sea Horse a coherent, safe foundation while staying within the existing CIOS kernel capabilities and the development-practice constraints. Future extensions can add async I/O, TLS, and richer time/date handling once the core is stable.
