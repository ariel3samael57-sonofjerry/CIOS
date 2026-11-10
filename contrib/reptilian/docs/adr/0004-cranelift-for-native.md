# ADR 0004 — Cranelift for the Native Backend

## Context
Options: LLVM, Cranelift, custom assembler.

## Decision
Cranelift.

## Rationale
- Much faster compile times than LLVM (target: <100ms for small files).
- Simpler FFI story for the interpreter-as-runtime fallback.
- JIT and AOT use the same IR, so `--jit` and `build` share code.

## Consequences
- Codegen quality is below LLVM (10–30% slower on some workloads).
  Acceptable for v0.5; LLVM backend can be added later behind the same
  `rept-native` trait.
- We depend on Cranelift's versioning (churn is real; pin versions).