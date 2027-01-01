# Draft Numerics Rigor Spec For Seal Engin

<!-- drafted by the CIOS dev queue (job #17505, model tier mid); merged on green CI, reported -->
## [requeue #8871] Draft numerics rigor spec for SEAL engineering apps

This specification defines the numerical rigor requirements for SEAL (Secure Engineering Analysis Library) engineering applications within the CIOS STEM kit. The spec addresses capability gaps in fixed-point arithmetic, error propagation tracking, and deterministic reproducibility across x86-64, aarch64, and riscv64 targets.

The numerics layer provides a freestanding C11 API for fixed-point types (Q16.16, Q8.24, Q32.32) with explicit rounding modes (truncate, round-to-nearest-even, round-up, round-down). Each operation returns a status code indicating exact, inexact, overflow, underflow, or invalid-operation conditions. Error bounds accumulate through a companion interval type that tracks worst-case deviation from real-valued results.

Deterministic reproducibility requires bit-identical results across architectures for identical inputs and rounding modes. The spec mandates software emulation of fused multiply-add where hardware FMA differs, and prohibits compiler optimizations that reorder floating-point operations. A test vector suite of 10,000 cases covers edge conditions: subnormals, NaN payloads, signed zeros, and boundary rounding cases.

The capability gap closure adds: (1) a validated fixed-point sqrt using Newton-Raphson with proven convergence bounds, (2) a matrix solver with condition-number estimation and pivot growth tracking, (3) Monte Carlo integration with stratified sampling and variance reduction, and (4) a walk-forward validation harness that enforces temporal ordering and prevents look-ahead bias.

Acceptance criteria: all test vectors pass on three architectures; CI gate validates bit-identical outputs; host gate confirms no mainnet, wallet, or secret dependencies; paper/testnet execution only.
