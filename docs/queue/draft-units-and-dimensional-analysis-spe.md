# Draft Units And Dimensional Analysis Spe

<!-- drafted by the CIOS dev queue (job #1604, model tier mid); merged on green CI, reported -->
## Draft units and dimensional analysis spec for SEAL

The SEAL language extension introduces a type-safe unit system aimed at engineering simulations and control software. Every numeric literal may be annotated with a unit expression built from a minimal set of base dimensions: length (L), mass (M), time (T), electric current (I), temperature (), amount of substance (N) and luminous intensity (J). Composite units are formed by multiplication, division and exponentiation, e.g., `m/s^2` or `kgm^2s^-3A^-1`. The compiler checks compatibility at assignment, function call and arithmetic boundaries, rejecting implicit conversions that would alter dimensional integrity. Unit inference propagates through expressions, allowing developers to omit explicit annotations when the result is unambiguous. A lightweight runtime library supplies conversion constants and a `unit_cast<T, U>(value)` helper for intentional scaling between compatible units.

All SEAL unit definitions reside in `seal/units.h`, a header that can be included without pulling in the full kernel. The implementation is pure C11, avoiding dynamic allocation and external dependencies, thus preserving the freestanding nature of the CIOS kernel. Unit tests are compiled with the existing `kernel/test` harness and must pass on the testnet CI before any documentation merge.  

## Mistakes ledger (2026-12-02 ET)  
- (ledger:junk-patch:2026-12-02) class `junk-patch` seen 103 time(s) in the last 24h. A usable document must start with a '## ' heading, stay in 100-450 words, use plain ASCII punctuation, and avoid code fences. Prefer a mid remote over a rushed easy/local path when the last reply was junk.  
- (ledger:host-gate:2026-12-02) class `host-gate` seen 3 time(s) in the last 24h. A change is not done until the host gate and tests pass. Fix the failing test before retrying a wider prompt.  
- (ledger:timeout:2026-12-02) class `timeout` seen 280 time(s) in the last 24h. If a backend times out, fail over to the next remote in the chain rather than lengthening a single call past the configured cap.

<!-- drafted by the CIOS dev queue (job #14625, model tier large); merged on green CI, reported -->
## Draft units and dimensional analysis spec for AI lang numerics

This document defines rules for numeric handling in the AI language subsystem of CIOS version 0.99.0. Every scalar and vector must carry an explicit unit tag at declaration and at each operation site. Supported base units include time in seconds, price in basis points, return as dimensionless ratio, volatility in annualized standard deviation, and drawdown as fraction of peak equity. Derived units form only through multiplication or division of existing tags. Addition or subtraction requires identical units on both sides. The checker rejects any expression that mixes incompatible dimensions such as adding a return ratio to a volatility value. Fitness functions in evolve and paper fitness modules must expose their input units in comments and must return a single dimensionless score. Monte Carlo and walk-forward routines must propagate unit tags through each simulated path. On mismatch the kernel logs the vector index and halts the current job. All test vectors carry known unit sets so that regression runs can verify dimensional integrity without external data. The specification applies only to paper or testnet workloads.
