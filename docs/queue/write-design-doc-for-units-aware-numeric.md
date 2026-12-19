# Write Design Doc For Units Aware Numeric

<!-- drafted by the CIOS dev queue (job #16375, model tier large); merged on green CI, reported -->
## Write design doc for units-aware numeric literals in CIOS languages

This document outlines the design for units-aware numeric literals in CIOS kernel languages. The goal is to prevent unit mismatch errors in financial and physical calculations by embedding unit metadata directly into numeric tokens. This approach ensures type safety at compile time without runtime overhead.

The design introduces a new literal syntax that pairs a numeric value with a unit identifier. For example, a value of one hundred basis points would be written as 100_bps. The compiler parses this into a struct containing the raw value and a unit enum. This struct is distinct from standard integer or floating-point types, preventing accidental assignment to incompatible units.

Unit conversion functions are provided for common transformations, such as basis points to decimals or seconds to milliseconds. These functions are pure and deterministic, suitable for freestanding C11 environments. The compiler enforces that arithmetic operations only occur between compatible units or between units and dimensionless scalars. Mismatched units result in a compile-time error, shifting bug detection from runtime to build time.

This feature targets the CIOS kernel shell and AI language modules. It does not affect existing code unless explicitly adopted. Migration is optional and incremental. Existing numeric literals remain valid as dimensionless values. New code should use units-aware literals for any quantity with physical or financial dimensions.

Testing includes unit tests for conversion functions and compile-time error cases. A test suite verifies that mismatched units fail to compile and that valid conversions produce correct results. The implementation must pass host gate and CI checks. No mainnet or live trading code is affected. This is a paper-only research feature for improving code correctness in quantitative modules.
