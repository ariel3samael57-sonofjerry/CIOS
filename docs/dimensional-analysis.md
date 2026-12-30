## Dimensional Analysis Ruleset for CIOS Contracts

This document specifies a dimensional analysis ruleset for CIOS smart contracts to enforce unit consistency across financial computations. All quantities carry explicit dimension tags: currency, time, price, volume, rate, and dimensionless.

Arithmetic operations are constrained: addition and subtraction require identical dimensions; multiplication and division combine dimensions according to physical rules; transcendental functions accept only dimensionless arguments.

Contracts must declare input and output dimensions in their ABI metadata. The verifier rejects any contract where dimension flow cannot be proven consistent from entry to exit.

Conversion between compatible dimensions (for example, price multiplied by volume yields notional) requires an explicit, audited conversion function that carries a proof obligation. The ruleset forbids implicit casts between currency and dimensionless values.

Implementation targets the freestanding C11 kernel. The ruleset operates at compile time through static assertions in contract code and at runtime through validated conversion functions provided by the kernel. No new kernel headers or test files are introduced by this specification; contracts adopt the ruleset by including dimension tags in their source and using the kernel's existing assertion macros.

This specification is paper-only; no mainnet deployment, no live keys, no secrets. Changes must pass the host gate and CI before merge.
