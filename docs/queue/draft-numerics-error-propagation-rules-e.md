# Draft Numerics Error Propagation Rules E

<!-- drafted by the CIOS dev queue (job #17409, model tier mid); merged on green CI, reported -->
## [requeue #8581] Draft numerics error-propagation rules extension

This document specifies error-propagation rules for fixed-point and floating-point numerics used in CIOS kernel subsystems. The rules apply to paper and testnet execution paths only; no mainnet, live trading, or secret material is involved.

The extension defines how arithmetic errors - overflow, underflow, division by zero, and NaN generation - propagate through kernel math routines including fitness calculators, risk models, and position-sizing helpers. Each operation returns a tagged result carrying a status code and a payload. Status codes are enumerated in `kernel/fixed_sqrt.c` and `kernel/fp_sqrt.c` and include OK, OVERFLOW, UNDERFLOW, DIV_ZERO, and INVALID_OP.

Propagation follows a fail-fast policy: any non-OK status aborts the current computation chain and returns the error to the caller. Callers must check status before using payloads. The rules also specify saturation behavior for fixed-point square roots and transcendental approximations used in drawdown and volatility metrics.

Unit tests in `kernel/fitness_calmar.c`, `kernel/fitness_drawdown.c`, and `kernel/paper_risk_kelly.c` exercise each error path. Tests fail without the propagation logic because unchecked overflows produce silent corruption in equity curves and risk limits. The host gate runs the test suite on x86_64 and aarch64; CI must be green before merge.
