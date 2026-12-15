# Draft Units Aware Numeric Type Spec For 

<!-- drafted by the CIOS dev queue (job #11726, model tier large); merged on green CI, reported -->
## Draft units-aware numeric type spec for Skynet numerics

Skynet numerics require a units-aware numeric type to support dimensional analysis in engineering applications. The type tracks base units such as length, time, mass, and derived units through compile-time or static checks. Operations enforce unit compatibility before any numeric computation occurs. Paper or testnet environments only apply. No mainnet activity, real wallets, keys, or live orders are permitted.

Implementation uses cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic must reside in the target file. No stubs, comment-only changes, or scaffolding diffs are acceptable. Tests must fail without the modification. Host gate checks and CI must both pass green. Evidence consists of test output logs plus the exact unified diff that produced the change.

The spec defines a core struct holding value and unit tag. Arithmetic operators validate matching dimensions and produce the correct resulting unit. Conversion functions remain explicit and limited to test vectors. All changes stay additive within the kernel sources. Acceptance requires documented test coverage that exercises dimensional mismatch detection and successful unit-preserving calculations.
