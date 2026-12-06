# Draft Spec For Dimensional Units In Ai L

<!-- drafted by the CIOS dev queue (job #1516, model tier large); merged on green CI, reported -->
## Draft spec for dimensional units in AI lang contracts

This specification defines a type system for dimensional analysis in AI language contracts. Every numeric value carries a dimension tag drawn from a closed set of base dimensions: time, length, mass, charge, temperature, amount, luminous intensity, and currency. Derived dimensions are products of base dimensions with integer exponents. The type checker enforces dimensional homogeneity on addition, subtraction, and comparison. Multiplication and division combine exponents. Transcendental functions require dimensionless arguments. Constants carry declared dimensions; literals without units are dimensionless.

Contracts declare input and output dimensions in their signatures. The verifier checks that every arithmetic operation preserves dimensional consistency across the call graph. Unit conversion is explicit: a conversion factor carries the ratio of two dimensionally equivalent units and is applied by multiplication. The kernel provides a registry of SI units and a minimal set of financial units (USD, EUR, BTC, ETH) with fixed conversion rates for testnet use. Rates are immutable during a contract execution.

The type system is decidable and runs in linear time relative to the AST size. Errors report the source location, expected dimension, and actual dimension. No runtime overhead exists for dimensionless code paths. The specification targets the CIOS AI language compiler (cios-cc) and the kernel shell interpreter. Test vectors cover all base dimensions, derived dimensions up to exponent 3, and conversion chains of length up to five.
