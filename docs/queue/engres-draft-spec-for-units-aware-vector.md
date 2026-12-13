# Engres Draft Spec For Units Aware Vector

<!-- drafted by the CIOS dev queue (job #9742, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for units-aware vector type in AI lang

ENGRES provides a paper-only language capability for units-aware vectors inside the AI lang subset used by CIOS. The feature adds dimensional tagging to vector operations so that type checks catch unit mismatches at compile time. All work remains restricted to testnet and paper environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Implementation uses the cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local. The change must place real logic inside the target file rather than stubs or comments. Tests must fail before the edit and pass after it. Host gate checks and full CI must both report green. Evidence consists of captured test output together with the exact diff that produced the result.

The spec requires a minimal addition to the existing ENGRES dimensional check path. Vectors carry explicit unit metadata that propagates through arithmetic and comparison operators. Acceptance occurs only when the updated kernel component demonstrates the new checks without altering unrelated files or weakening existing guards. All steps follow the documented development practices that avoid junk patches and favor verifiable remote paths.
