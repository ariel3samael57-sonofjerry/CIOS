# Engres Document Units System Usage In Ci

<!-- drafted by the CIOS dev queue (job #16537, model tier mid); merged on green CI, reported -->
## ENGRES Units System in CIOS Engineering Calculator

The ENGRES module provides dimensional analysis for numerical kernels in the CIOS kernel. It enforces unit consistency across financial and scientific computations without runtime overhead. The system operates at compile time through typed constants and static assertions, ensuring that quantities such as price, volume, volatility, and time carry explicit dimension tags. Each arithmetic operation validates compatible units; mismatches produce build failures rather than silent corruption.

Units are defined as integer powers of base dimensions: mass, length, time, current, temperature, amount, and luminous intensity. Financial quantities map to derived dimensions - price as energy per amount, volatility as inverse square root of time, and position size as dimensionless ratios. The checker rejects addition of incompatible dimensions and tracks scaling factors through multiplication and division.

Integration with the CIOS build system occurs via a dedicated compilation pass that scans annotated source files. Annotations use standard C attributes on variable declarations and function signatures. The pass emits no object code; it only verifies dimensional soundness and reports violations with source locations. This design keeps the kernel freestanding and avoids linking against external libraries.

Test coverage includes unit conversion tables, compound expression validation, and edge cases such as transcendental functions on dimensioned arguments. All tests run in the paper-only CI pipeline with no network access or secret material. The ENGRES verifier is invoked automatically during the kernel build and must pass for any merge to proceed.
