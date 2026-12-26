# Spec Cios Native Standard Libraries For The Snail Language

<!-- drafted by the CIOS dev queue (job #520, model tier tiny); merged on green CI, reported -->
## Spec: CIOS-native standard libraries for the Snail language

This document defines the initial CIOS-native standard libraries for the Snail language, located under /root/cios/languages. The design prioritizes safety, determinism, and minimal footprint, aligning with the kernel's freestanding C11 constraints. No live trading, secrets, or external network calls are permitted in these libraries.

The first library is snail.core, providing basic types, memory management, and error handling. It borrows the concept of Result types from Rust to enforce explicit error propagation, rejecting implicit exceptions. The second library, snail.io, wraps kernel console and file descriptors. It exposes read, write, and close operations, mirroring the kernel's fd.c interface but with strict bounds checking. The third library, snail.time, provides monotonic clock access via the kernel's PIT or TSC, rejecting wall-clock time to ensure reproducibility in test environments.

Concurrency is handled by snail.sync, which offers mutexes and condition variables. This module rejects goroutine-style scheduling in favor of cooperative multitasking, matching the kernel's single-threaded execution model. The snail.parse library provides a simple recursive descent parser for configuration files, borrowing from Python's configparser but rejecting dynamic code execution. Testing utilities in snail.test provide assert functions and test runners that integrate with the kernel's journal.c for logging.

All libraries must be pure, with no side effects outside their defined scope. Module loading is static, avoiding dynamic linking complexities. The API sketches are minimal, focusing on essential operations. This approach ensures that Snail remains a safe, predictable language for kernel-level tasks, adhering to CIOS development practices. Future expansions will follow the same principles, ensuring consistency and reliability across the system.
