# Write Design Note For Dimensional Units 

<!-- drafted by the CIOS dev queue (job #8271, model tier mid); merged on green CI, reported -->
## Design Note for Dimensional Units in Future SC Templates

This document establishes the standard for dimensional unit handling in future smart contract templates. All financial metrics must explicitly define their units to prevent silent scaling errors. Returns are expressed in basis points, volatility in annualized basis points, and drawdowns in basis points. This ensures consistent comparison across strategies and backtests.

The kernel source tree already contains modules like fitness_calmar.c and tail_risk.c that operate on raw double values. These modules assume inputs are pre-scaled. Future templates must include a validation layer that checks input magnitudes against expected ranges. For example, a return value exceeding 10000 basis points should trigger a warning, as it implies unrealistic performance.

Unit conversion functions must be pure and deterministic. They should not rely on global state or external configuration. This allows for easy unit testing and verification. The conversion logic should be isolated in a dedicated module, such as units.c, to keep the core strategy logic clean.

Documentation for each template must specify the exact units for all input and output parameters. This includes intermediate calculations. For instance, if a strategy calculates a Sharpe ratio, the documentation must state that the input returns are in basis points and the output is dimensionless.

This approach reduces the risk of unit mismatch bugs, which are common in financial software. It also makes it easier for new developers to understand the codebase. By enforcing explicit units, we improve the reliability and maintainability of our smart contract templates. This standard applies to all new templates and should be retrofitted into existing ones during major updates.
