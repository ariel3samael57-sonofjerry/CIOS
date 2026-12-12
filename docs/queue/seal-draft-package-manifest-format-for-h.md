# Seal Draft Package Manifest Format For H

<!-- drafted by the CIOS dev queue (job #8381, model tier large); merged on green CI, reported -->
## SEAL: Draft package manifest format for hosted modules

The draft package manifest format supports hosted modules under the package manager for CIOS version 0.99.0. All work remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, secrets, or live starts permitted. Model selection follows the cios-model fallback chain of gemini then groq then openrouter then local. 

A manifest entry lists module name, version, dependencies, and entry points in plain text fields. Real logic must reside in the target file rather than stubs or comments. Tests must fail without the proposed change. The host gate must pass along with green CI before any merge. Evidence consists of failing test output prior to the edit plus the resulting unified diff after the edit. Changes stay additive and respect load limits on t3.micro instances. This format enables reproducible module hosting while meeting all acceptance gates.
