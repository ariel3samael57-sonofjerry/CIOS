# Draft Spec For Units Dimensional Analysi

<!-- drafted by the CIOS dev queue (job #8075, model tier large); merged on green CI, reported -->
## Draft spec for units/dimensional analysis in SEAL

This document outlines a paper-only language design for dimensional analysis inside SEAL. All work stays on testnet or simulated runs. No mainnet activity, wallets, keys, or live orders are permitted at any stage. The implementation uses the cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside in the target module rather than stubs or comments. Tests are required to fail in the absence of the change and to pass after it, followed by host gate verification and green CI. Evidence consists of captured test output together with the exact diff that produced the result. The design adds unit tracking to expressions, enforces consistent dimensions during evaluation, and records mismatches for later review. Changes remain additive and confined to kernel sources already present in the tree. Acceptance occurs only after the full gate sequence completes without regression.

<!-- drafted by the CIOS dev queue (job #13707, model tier tiny); merged on green CI, reported -->
## Draft spec for units / dimensional analysis in SEAL contracts

The SEAL language shall provide built-in support for compile-time dimensional analysis to prevent unit-related bugs in smart contracts. Every numeric literal may be annotated with a unit identifier, e.g. `5.0[m]` for meters or `3.2[kgm/s^2]` for newtons. The compiler must track unit expressions through arithmetic operators, function calls and struct fields, rejecting any operation that combines incompatible dimensions. Implicit conversion is only allowed when a unit is dimensionless or when an explicit `as` cast is supplied with a documented conversion factor.

Units are defined in a central registry file `seal/units.seal`. Each entry specifies a base dimension vector (length, mass, time, electric current, temperature, amount, luminous intensity) and a scaling factor relative to the SI base. Users may extend the registry with custom units, provided they reference existing base dimensions.

When a contract is compiled, the compiler emits a metadata section listing all unit-annotated symbols and their resolved dimensions. Runtime checks are not required; all verification occurs at compile time. Errors must include the source location and a clear description of the mismatched dimensions. This spec enables deterministic, zero-cost unit safety for SEAL contracts on testnet deployments.
