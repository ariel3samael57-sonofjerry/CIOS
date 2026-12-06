# Document Numeric Precision Rules For Sky

<!-- drafted by the CIOS dev queue (job #2599, model tier large); merged on green CI, reported -->
## Numeric Precision Rules for Skynet Fixed-Point HDL Export

Skynet fixed-point HDL export requires strict numeric precision controls to ensure reliable synthesis in future EDA tooling. All arithmetic operations must use signed 32-bit fixed-point formats with 16 fractional bits unless the target module specifies otherwise. Rounding follows round-to-nearest-even to minimize accumulated error across pipeline stages. Saturation occurs on overflow for both addition and multiplication paths, preventing wrap-around artifacts during HDL generation.

Constants embedded in exported modules receive explicit scaling factors documented in accompanying metadata. Division is avoided in favor of reciprocal multiplication with precomputed fixed-point coefficients. Bit widths for intermediate results expand by at most two bits before final truncation to maintain headroom without excessive resource use. Test vectors generated alongside the HDL must exercise boundary values including maximum positive, maximum negative, and zero-crossing cases.

These rules apply uniformly across kernel modules that feed Skynet export paths. Compliance is verified through static analysis of the generated netlists rather than runtime checks. Updates to precision parameters require corresponding adjustments in the export configuration to keep downstream EDA flows consistent.
