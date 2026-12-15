# Seal Specify Minimal Package Manifest Fo

<!-- drafted by the CIOS dev queue (job #12002, model tier large); merged on green CI, reported -->
## SEAL: Specify minimal package manifest format

SEAL defines a minimal package manifest for paper-only stdlib components in CIOS version 0.99.0. The format lists package name, version string, required kernel modules from kernel/, and test vectors only. All entries remain restricted to testnet or paper execution. No mainnet references, real wallets, keys, or live orders appear. The manifest uses plain text fields separated by newlines for direct parsing in freestanding C11 code. Cios-model processes the manifest with a strict fallback chain of gemini then groq then openrouter then local inference. Real logic must reside in the target file with passing tests that fail before the change. Host gate checks and CI must both report green status. Evidence consists of captured test output plus the exact unified diff. The document stays between 120 and 300 words, begins with a level-two heading, and contains only plain ASCII sentences without fences or redundant text.
