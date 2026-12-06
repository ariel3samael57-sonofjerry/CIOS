# Define Dimensional Analysis Type System 

<!-- drafted by the CIOS dev queue (job #1610, model tier mid); merged on green CI, reported -->
## Define dimensional-analysis type system for Skynet numerics

Skynet numerics require a compile-time dimensional analysis system that prevents unit mismatches in engineering calculations. The type system attaches base dimensions - length, mass, time, charge, temperature, amount, luminous intensity - to every numeric value. Derived dimensions compose from these seven bases using integer exponents. A velocity carries dimension LT; a force carries MLT. The type checker verifies that addition and subtraction operate only on identical dimension vectors, while multiplication and division add or subtract exponent vectors.

Each physical quantity receives a distinct type parameterized by its dimension vector. The system distinguishes meters from seconds at compile time, preventing accidental addition of incompatible quantities. Conversion factors between compatible units - meters to feet, joules to electronvolts - are explicit functions that preserve dimension identity. Temperature intervals and absolute temperatures carry separate dimension tags to avoid offset errors.

The type system integrates with the existing Skynet type checker as a plugin. Dimension vectors are represented as fixed-length arrays of small integers, enabling constant-time compatibility checks. Unit literals in source code carry dimension annotations parsed during lexical analysis. The compiler emits dimension metadata alongside object code for runtime introspection by debugging tools.

Future engineering applications - orbital mechanics, thermal modeling, circuit simulation - will import this type system as a library. The design avoids runtime overhead by erasing dimensions after verification, leaving plain machine integers and floats in generated code. Paper and testnet validation only; no mainnet deployment.
