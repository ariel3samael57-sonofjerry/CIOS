# Requeue 4835 Engres Write Seal Based Lin

<!-- drafted by the CIOS dev queue (job #17577, model tier mid); merged on green CI, reported -->
## Design

The ENGRES linear solver stub implements a minimal, deterministic Gaussian elimination routine for small, fixed-size matrices. It targets the engineering experiment kit, providing a baseline for numerical stability checks without external dependencies. The core logic resides in kernel/engres.c, replacing the previous dimensional check placeholder with actual arithmetic operations.

The solver accepts a coefficient matrix and a right-hand side vector. It performs partial pivoting to mitigate numerical instability, a standard requirement for robust linear algebra in kernel space. The implementation uses double-precision floating-point arithmetic, consistent with other fitness and risk modules in the kernel. Memory allocation is static, avoiding dynamic heap calls that could introduce latency or fragmentation in the freestanding environment.

This change supports the broader goal of integrating scientific computing capabilities into the CIOS kernel. By providing a working linear solver, the system can now validate complex engineering models directly on the host. The design prioritizes correctness over speed, as the primary use case is verification rather than high-throughput simulation.

Tests for this module verify that the solver correctly inverts known matrices and handles singular systems by returning a specific error code. These tests fail without the implementation, ensuring the stub is not merely scaffolding. The host gate confirms that the solver produces expected results within a tight tolerance. CI integration ensures that any regression in numerical stability is caught immediately.

The patch modifies only kernel/engres.c and adds corresponding test cases. It does not alter existing system calls or memory management structures. This isolation minimizes risk and keeps the diff minimal. The approach aligns with the principle of solving problems once, correctly, without introducing unnecessary complexity. By focusing on a single, well-defined function, the design remains maintainable and easy to audit. Future extensions can build upon this foundation, adding support for larger matrices or iterative methods if required by specific engineering experiments.
