# Design Units And Dimensional Analysis St

<!-- drafted by the CIOS dev queue (job #1522, model tier mid); merged on green CI, reported -->
## Design units and dimensional-analysis stdlib module for Skynet numerics

This document specifies the API and error rules for a dimensional-analysis standard library module in Skynet numerics. The module provides compile-time and run-time unit tracking for physical quantities, preventing dimension mismatches in numeric kernels.

The public API exposes a `Unit` type parameterized by seven base dimensions: length, mass, time, current, temperature, amount, and luminous intensity. Composite units are constructed via `mul`, `div`, and `pow` operations on `Unit` values. A `Quantity<T, U>` wrapper binds a numeric value of type `T` to a unit `U`. Arithmetic operators on `Quantity` enforce dimensional compatibility: addition and subtraction require identical units; multiplication and division combine units per the algebra of dimensions.

Conversion between compatible units is explicit via `convert(q, target_unit)`, which applies a compile-time verified scale factor. Incompatible conversions are rejected at compile time when units are known statically, and raise a `DimensionError` at run time when units are dynamic.

Error rules: all dimension mismatches produce a `DimensionError` with a descriptive message naming the expected and actual unit signatures. Overflow in scale-factor computation raises `ScaleOverflow`. Division by a zero quantity raises `DivByZero`. The module does not perform implicit coercions; every unit change is an explicit call.

The design is exercised by the numeric rigor feature test suite, which validates dimensional correctness across linear algebra, ODE solvers, and signal processing kernels. Paper and testnet only; no mainnet, wallets, keys, or secrets.
