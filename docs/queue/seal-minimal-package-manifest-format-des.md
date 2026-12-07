# Seal Minimal Package Manifest Format Des

<!-- drafted by the CIOS dev queue (job #3091, model tier mid); merged on green CI, reported -->
## SEAL: minimal package manifest format design note

This design note describes a minimal package manifest format intended for SEAL language packaging research. Work remains restricted to paper studies and testnet builds with no mainnet activity or live assets permitted. The format keeps entries short to match kernel memory and parsing limits in files such as kernel/evolve.c and kernel/shell.c.

Core fields record package name, version string, target architecture list, and module dependencies drawn only from the documented kernel sources. Optional sections note fallback model order: cios-model first, followed by gemini, groq, openrouter, and local execution last. This chain reduces wasted calls while preserving output quality during repeated research runs.

Manifests stay additive and never overwrite prior Drive entries. Every token earns its place through exact wording and removal of any redundant prose. Documents begin with a level-two heading, stay between 120 and 300 words, and use only plain ASCII punctuation without fences or blocks. The resulting format supports later integration into CIOS packaging flows once test vectors confirm stability.
