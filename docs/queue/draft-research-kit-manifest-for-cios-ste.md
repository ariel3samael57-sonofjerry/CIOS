# Draft Research Kit Manifest For Cios Ste

<!-- drafted by the CIOS dev queue (job #12403, model tier large); merged on green CI, reported -->
## Draft research kit manifest for CIOS STEM tooling

The research kit supplies named datasets that list required features for kernel experiments in CIOS version 0.99.0. All work stays on paper or testnet paths. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. Model selection follows the cios-model chain with ordered fallbacks to gemini, then groq, then openrouter, then local execution. 

Acceptance demands real logic placed inside the target file. Stubs, comment-only blocks, and scaffolding changes are rejected. Tests must fail before the edit and pass after it. Host gate checks plus full CI must both report green. Evidence consists of captured test output together with the exact diff that produced the result. 

The manifest records dataset names, feature lists, and verification steps only. Every entry follows additive drive rules and unified-diff format that applies cleanly. Changes target kernel sources under the stated constraints and produce measurable outcomes without extra cycles or repeated attempts.
