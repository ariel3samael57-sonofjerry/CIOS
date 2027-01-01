## Linear-algebra matrix ops extension for AI lang stdlib

This paper-only specification adds deterministic fixed-point matrix operations to the CIOS AI language standard library for engineering tooling workloads. The kernel already provides a minimal stub at `kernel/linear_solver.c` that exercises basic matrix operations. This extension promotes that stub into a reusable stdlib module using 32-bit fixed-point Q16.16 arithmetic suitable for freestanding C11 targets on x86-64, aarch64, and riscv64.

The API surface is intentionally small: `mat_mul`, `mat_transpose`, `mat_cholesky`, `mat_lu_solve`, and `mat_invert` for positive-definite inputs. Each function validates dimensions and returns an error code. Memory is allocated from the kernel heap via `kmalloc` with explicit caller-owned lifetimes. No dynamic dispatch or function pointers are used.

Test vectors are derived from the existing Monte Carlo and walk-forward modules in the kernel tree (`kernel/backtest_walkforward.c`, `kernel/batch_walkforward.c`). The extension compiles only when `CONFIG_AI_LANG_LINEAR_ALGEBRA` is enabled. CI gates require the test harness to pass on all three architectures before merge. No mainnet deployment, real wallets, or secrets are involved.
