# Spec Cios Native Standard Libraries For The Octopus Language

<!-- drafted by the CIOS dev queue (job #508, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Octopus language  

Octopus will ship a minimal but extensible set of native libraries that map directly onto the CIOS kernel services. All libraries live under **/root/cios/languages/octopus/std** and expose a flat module hierarchy.  

* **collections** - modules `vector`, `map`, `set`. Public API includes `new()`, `push()`, `pop()`, `insert()`, `remove()`, `len()`, and iterator helpers `each(fn)`. Borrow iterator design from Rust; reject mutable-global containers to keep the kernel memory model safe.  

* **strings** - module `str`. Functions `from_bytes([]byte)`, `to_bytes(str)`, `len()`, `concat()`, `split(sep)`, `trim()`. Adopt UTF-8 handling like Go; avoid complex locale APIs.  

* **io** - module `io`. Types `Reader`, `Writer`, `StdIn`, `StdOut`. Methods `read(buf)`, `write(buf)`, `flush()`. Implement on top of the kernel's `vfs` and `console` drivers; no network sockets are exposed here.  

* **concurrency** - module `task`. Functions `spawn(fn)`, `join(handle)`, and a lightweight channel type `chan<T>` with `send`, `receive`. Model after Go's goroutine and channel pattern but use the kernel's scheduler and eventfd for wake-up.  

* **error** - module `result`. Enum `Result<T,E>` with variants `Ok(T)` and `Err(E)`. Helper `unwrap_or(default)` and `expect(msg)`. Inspired by Rust; reject exception-style unwinding.  

* **time** - module `time`. Types `Instant`, `Duration`. Functions `now()`, `sleep(dur)`, `elapsed(instant)`. Use the kernel PIT/HPET interface; no calendar APIs.  

* **parsing** - module `json`. Minimal `parse(str) -> Result<Value,Error>` and `stringify(Value)`. Borrow the simple token model from Python's json module; omit streaming parsers.  

* **testing** - module `test`. Macro-like `assert_eq(a,b)` and `run(test_fn)`. Provide a test runner that reports through the kernel console; no external test harness.  

* **logging** - module `log`. Levels `debug`, `info`, `warn`, `error`. Function `log(level, msg)`. Hook into the kernel's `panic` and `console_write`; discard file-based logs to avoid persistent storage concerns.  

All libraries are deliberately sandboxed: they never touch real wallets, live trading feeds, or external secrets. They rely only on existing kernel services (vfs, console, scheduler, eventfd) and avoid adding new hardware drivers. This keeps the initial Octopus standard library safe, portable across the supported arches, and ready for incremental growth.
