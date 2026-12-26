# Spec Cios Native Standard Libraries For The Skynet Language

<!-- drafted by the CIOS dev queue (job #519, model tier mid); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Skynet language

This document outlines the initial CIOS-native standard libraries for the Skynet language, located under /root/cios/languages. The design prioritizes safety, determinism, and minimal footprint, rejecting external dependencies and live network operations.

The core library set includes:
1. Collections: Fixed-size arrays and hash maps. Borrow from Rust's ownership model to prevent data races. Reject dynamic resizing to maintain memory predictability.
2. Strings: Immutable byte sequences with UTF-8 validation. Borrow from Go's string semantics. Reject mutable string buffers to simplify garbage collection.
3. I/O: Synchronous file and console access via VFS. Borrow from C's file descriptors. Reject asynchronous I/O to reduce kernel complexity.
4. Concurrency: Message-passing actors. Borrow from Erlang's isolation. Reject shared-memory threading to avoid race conditions.
5. Errors: Result types with explicit error codes. Borrow from Rust's Result enum. Reject exceptions to ensure predictable control flow.
6. Time: Monotonic clock and sleep primitives. Borrow from POSIX time APIs. Reject wall-clock time for scheduling to avoid drift.
7. Parsing: Recursive descent parser combinators. Borrow from Haskell's parser combinators. Reject regex engines to reduce memory overhead.
8. Testing: Unit test framework with deterministic seeds. Borrow from Go's testing package. Reject randomized testing to ensure reproducibility.
9. Logging: Structured log events with severity levels. Borrow from JSON logging standards. Reject unstructured text logs to enable machine parsing.
10. Modules: Static module linking with explicit dependencies. Borrow from C's header files. Reject dynamic loading to prevent supply chain attacks.

All libraries must compile to freestanding C11. No external network calls, no secret management, and no live trading interfaces. The scope remains strictly within the CIOS kernel environment. Implementation will follow the CIOS development practices, ensuring all changes are additive and verifiable. This specification serves as the foundation for future Skynet language development, focusing on reliability and security.
