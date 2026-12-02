# Write Specification For Units And Dimens

<!-- drafted by the CIOS dev queue (job #1535, model tier mid); merged on green CI, reported -->
## Write specification for units and dimensional analysis in SEAL stdlib

This document specifies the units and dimensional analysis subsystem for the SEAL standard library. The subsystem provides compile-time and runtime verification of physical quantities across arithmetic operations, function calls, and storage.

Required operators include addition and subtraction restricted to identical dimensions, multiplication and division that combine or cancel dimensions, exponentiation with integer powers that scale dimensions accordingly, and comparison operators that require dimensional compatibility. Compound assignment operators mirror their binary counterparts. The system supports base dimensions of length, mass, time, electric current, thermodynamic temperature, amount of substance, and luminous intensity. Derived dimensions such as velocity, acceleration, force, energy, power, pressure, frequency, and electrical units are constructed from base dimensions.

Error cases cover dimension mismatch on addition or subtraction, invalid exponentiation with non-integer powers, division by zero-dimension quantities where disallowed, overflow in dimension exponent representation, and incompatible unit conversions between systems such as SI and imperial. The specification defines a canonical representation for each dimension as a vector of seven rational exponents. Unit literals carry both magnitude and dimension metadata. Conversion factors between compatible units are stored as exact rational numbers where possible. The type system rejects programs with unresolved dimension conflicts at compile time for constant expressions and inserts runtime checks for dynamic values. Serialization formats preserve dimension metadata alongside numeric values.
