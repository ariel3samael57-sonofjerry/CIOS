# Specify Linear Solver Extension In Skyne

<!-- drafted by the CIOS dev queue (job #7499, model tier mid); merged on green CI, reported -->
## Specify linear solver extension in Skynet for simulation apps

The linear solver extension adds a small, deterministic numerical kernel to Skynet for simulation workloads that require solving linear systems. The interface exposes a single entry point `skynet_linear_solve` accepting a dense matrix in row-major order, a right-hand side vector, and an output vector. The solver uses LU decomposition with partial pivoting in fixed-point arithmetic to avoid floating-point nondeterminism across architectures. Matrix dimensions are bounded by `SKYNET_MAX_MATRIX_DIM` (default 64) to guarantee stack allocation and bounded execution time.

The extension integrates with the existing scheduler through a new syscall `SYS_LINEAR_SOLVE` that validates input pointers, checks dimension limits, and dispatches to the solver. On success the syscall returns zero and writes the solution to the output buffer; on singular matrices or dimension violations it returns `-EINVAL`. No dynamic allocation occurs inside the solver; all workspace is provided by the caller via a preallocated scratch buffer sized `dim * dim + dim` elements.

Tests cover identity matrices, diagonal dominance, near-singular cases, and maximum dimension. A property test verifies that `A * x  b` holds within fixed-point tolerance for random well-conditioned matrices. The solver is disabled by default and enabled via `CONFIG_SKYNET_LINEAR_SOLVER=y` in the kernel config. Documentation includes a usage example in the shell `linsolve` command and a benchmark harness measuring cycles per solve at each supported dimension.
