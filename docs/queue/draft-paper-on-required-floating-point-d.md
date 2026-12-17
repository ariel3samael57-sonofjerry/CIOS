# Draft Paper On Required Floating Point D

<!-- drafted by the CIOS dev queue (job #14915, model tier large); merged on green CI, reported -->
## Draft paper on required floating-point determinism guarantees for CIOS

Floating-point operations appear throughout CIOS fitness, risk, and simulation modules. Files such as evolve.c, paper_fitness.c, fitness_drawdown.c, monte_carlo.c, and kelly.c rely on double-precision arithmetic for regime detection, drawdown limits, and position sizing. These calculations must produce identical results on every supported architecture when the same inputs are supplied.

Current kernel sources provide no explicit guarantees on rounding mode, NaN propagation, or subnormal handling. The absence of such rules creates divergence between x86-64, aarch64, and riscv64 builds during repeated paper backtests. Determinism is required for reproducible walk-forward experiments and for any later comparison against fixed-point baselines already present in evolve.c.

A minimal specification would mandate IEEE-754 round-to-nearest-even, forbid fused multiply-add unless explicitly enabled, and require identical treatment of signed zeros. Enforcement would occur through compile-time flags and a small runtime check executed at kernel initialization. All paper-only modules would then be required to pass cross-architecture test vectors before acceptance.

Such rules reduce nondeterministic variance in reported metrics while preserving the existing freestanding C11 constraint. Implementation remains limited to testnet and paper environments.
