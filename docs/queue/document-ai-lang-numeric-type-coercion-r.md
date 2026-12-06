# Document Ai Lang Numeric Type Coercion R

<!-- drafted by the CIOS dev queue (job #1577, model tier large); merged on green CI, reported -->
## Document AI lang numeric type coercion rules for engineering apps

This section defines the strict numeric type coercion rules for the CIOS AI language, supporting the numerics rigor roadmap. These rules apply to all engineering applications running within the kernel environment. The system enforces explicit type boundaries to prevent silent data corruption in critical calculations.

Integer types remain distinct from floating-point types. Implicit conversion from integer to float is permitted only when precision loss is mathematically negligible for the specific engineering context. Conversely, converting float to integer requires explicit truncation or rounding directives. No implicit float to integer casts are allowed. This prevents accidental loss of fractional data in sensor readings or control loops.

All arithmetic operations must respect the target type. Mixed-type operations promote operands to the wider type before execution. This ensures consistent results across different hardware architectures. The compiler, cios-cc, enforces these rules at compile time. Any violation results in a hard error, not a warning. This aligns with the CIOS principle of fail-fast behavior for safety-critical systems.

The documentation specifies exact behavior for edge cases. Overflow in integer arithmetic wraps around modulo the type size. This is documented clearly to avoid ambiguity. Floating-point overflow results in infinity, following IEEE 754 standards. These behaviors are deterministic and testable.

These rules support the numerics rigor roadmap by providing a clear, auditable standard. Engineers can rely on consistent behavior across all CIOS versions. The documentation is paper-only and does not involve live trading or mainnet operations. It serves as a reference for developers building engineering apps on the CIOS kernel. The focus remains on correctness and predictability. This approach reduces the risk of subtle bugs in complex systems. The rules are designed to be simple and easy to verify. They form the foundation for future enhancements in numeric handling.
