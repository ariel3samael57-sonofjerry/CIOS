# Write Design Note For Dataset Loader Pri

<!-- drafted by the CIOS dev queue (job #3036, model tier large); merged on green CI, reported -->
## Design Note for Dataset Loader Primitive in SEAL

The dataset loader primitive provides a minimal interface for ingesting research data into SEAL experiment tooling. It supports paper-only and testnet workflows with strict separation from any live execution paths. The primitive accepts a source descriptor and returns a validated stream handle while enforcing hash checks on every batch to prevent drift.

Implementation follows the established fallback chain: cios-model first, then gemini, groq, openrouter, and local only when prior options are unavailable. Each step records outcome metrics without retry loops. The loader remains additive, writing new entries to existing Drive locations rather than overwriting prior files.

Integration occurs through the kernel shell and vfs layers already present in CIOS 0.99.0. No new drivers or memory allocators are introduced. The design limits surface area to a single entry point and one configuration struct, ensuring the change applies cleanly under git apply with exact hunk counts preserved.

All operations stay within the documented research kit boundaries. Token usage is tracked per call to maintain efficiency across the scheduler. This approach aligns with observed success patterns for test_vectors and avoids classes of prior failures tied to oversized or non-applicable patches.
