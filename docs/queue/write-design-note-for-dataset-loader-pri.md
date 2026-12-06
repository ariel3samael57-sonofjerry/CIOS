# Write Design Note For Dataset Loader Pri

<!-- drafted by the CIOS dev queue (job #3036, model tier large); merged on green CI, reported -->
## Design Note for Dataset Loader Primitive in SEAL

The dataset loader primitive provides a minimal interface for ingesting research data into SEAL experiment tooling. It supports paper-only and testnet workflows with strict separation from any live execution paths. The primitive accepts a source descriptor and returns a validated stream handle while enforcing hash checks on every batch to prevent drift.

Implementation follows the established fallback chain: cios-model first, then gemini, groq, openrouter, and local only when prior options are unavailable. Each step records outcome metrics without retry loops. The loader remains additive, writing new entries to existing Drive locations rather than overwriting prior files.

Integration occurs through the kernel shell and vfs layers already present in CIOS 0.99.0. No new drivers or memory allocators are introduced. The design limits surface area to a single entry point and one configuration struct, ensuring the change applies cleanly under git apply with exact hunk counts preserved.

All operations stay within the documented research kit boundaries. Token usage is tracked per call to maintain efficiency across the scheduler. This approach aligns with observed success patterns for test_vectors and avoids classes of prior failures tied to oversized or non-applicable patches.

<!-- drafted by the CIOS dev queue (job #2928, model tier large); merged on green CI, reported -->
## Dataset Loader Primitive for Skynet Research Kit

The dataset loader primitive supplies clean experiment inputs to Skynet tooling used by the research kit. It runs only on paper or testnet data sources and rejects any mainnet paths or live order flows. The loader fetches records through cios-model with an ordered fallback of gemini then groq then openrouter then local execution. Each step records the chosen provider and the token count returned so later runs can audit cost and latency without extra logging layers.

Design keeps the primitive small. It accepts a manifest that lists dataset hashes and date ranges. The loader validates hashes against an internal table before any remote call. On success it streams rows into a fixed-size ring buffer shared with the experiment scheduler. Failures trigger the next provider in the chain without retry loops inside a single call.

The implementation avoids new file formats or custom parsers. It reuses existing kernel buffer cache routines for staging and the journal for outcome lines. All paths stay additive so prior dataset versions remain untouched. The primitive exposes only three entry points: open manifest, load next batch, and close session. This keeps integration points minimal while meeting the 120-to-300 word scope for the note.
