# Cios Dev Python Runtime Or Native Worker

<!-- drafted by the CIOS dev queue (job #15345, model tier mid); merged on green CI, reported -->
## Design

The CIOS kernel supports two execution paths for external tasks: a Python runtime and a native worker. The Python path uses a minimal interpreter embedded in the kernel to execute scripts without external dependencies. It handles basic arithmetic, string manipulation, and file I/O through the VFS. The native worker path compiles C code into shared objects loaded via the ELF loader. This approach reduces overhead for performance-critical tasks.

Both paths share the same syscall interface. Tasks are submitted via the job scheduler, which assigns them to available cores. The scheduler respects the t3.micro load guard, preventing local LLM inference from running alongside evolve processes. Memory allocation uses the kernel heap for Python objects and the slab allocator for native workers.

Security is enforced through the VFS and permission checks. Python scripts run in a sandboxed environment with restricted access to system resources. Native workers are verified using supply chain checks before loading. The ELF loader validates signatures and checksums to prevent unauthorized code execution.

Logging is handled by the journal subsystem. Both runtimes write to the same journal, ensuring consistent audit trails. Error handling follows the standard kernel exception model, with specific error codes for each failure type. The design prioritizes simplicity and reliability over feature completeness.

Testing covers both paths with unit tests for individual functions and integration tests for end-to-end workflows. Tests run in CI to ensure compatibility across architectures. The Python runtime is tested against a subset of the standard library, while native workers are tested with sample C programs. Performance benchmarks measure execution time and memory usage for both paths.

Documentation includes API references for both runtimes, with examples showing how to submit tasks and handle results. The design document outlines future extensions, such as support for additional languages and improved scheduling algorithms. The current implementation focuses on core functionality, with optimizations deferred to later phases.
