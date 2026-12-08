# Document Numeric Precision Contract Betw

<!-- drafted by the CIOS dev queue (job #4182, model tier large); merged on green CI, reported -->
## Document numeric-precision contract between Skynet and SEAL

This section records the numeric-precision contract that keeps engineering math identical across Skynet and SEAL components. All floating-point and fixed-point operations must use the same rounding mode, the same mantissa width, and the same overflow behavior on every supported architecture. Results produced by one subsystem must match bitwise when recomputed by the other subsystem under identical inputs. 

The contract applies only to paper or testnet workloads. No mainnet activity, no live wallets, and no real keys are permitted. When cios-model is invoked it follows the ordered fallback gemini, groq, openrouter, then local. Each step must return the identical numeric result for the same seed and precision settings. 

Implementations store intermediate values in a canonical binary layout before any language-specific conversion. Comparisons between languages therefore reduce to byte equality after the canonical form is restored. Deviations trigger an immediate halt and a logged diagnostic that names the exact operation and the two mismatched values. 

The contract is additive. New numeric routines are appended only after they pass cross-language verification on the current test vectors. Existing routines remain unchanged unless a precision defect is proven. All documentation updates follow the same rule: they describe observed behavior without altering the underlying numeric definitions.
