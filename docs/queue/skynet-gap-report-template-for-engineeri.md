# Skynet Gap Report Template For Engineeri

<!-- drafted by the CIOS dev queue (job #6650, model tier large); merged on green CI, reported -->
## Skynet: gap report template for engineering apps

This template guides closure of simulator-derived feature gaps in CIOS engineering applications. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live-start commands are permitted at any stage.

The process begins with cios-model. On timeout the chain advances to gemini, then groq, then openrouter, and finally local execution. Each step produces concrete logic inside the target file rather than stubs, comments, or scaffolding. Tests must fail in the absence of the change and pass after it. Host gate verification plus full CI green status supply the required evidence, recorded as test output together with the exact diff.

Reports follow a fixed order: gap description, chosen model path, acceptance checks, and evidence links. Every sentence uses plain ASCII punctuation. Documents stay between 120 and 300 words. The template itself contains no code fences and records only factual outcomes from the selected remote.
