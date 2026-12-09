# Draft Spec For Dataset Loader Primitive 

<!-- drafted by the CIOS dev queue (job #5099, model tier large); merged on green CI, reported -->
## Draft spec for dataset loader primitive in Skynet for experiment tooling

The dataset loader primitive supplies experiment tooling in Skynet with controlled access to paper or testnet data sources only. It loads structured records for training, validation, and backtesting while enforcing strict separation from any live execution paths. The primitive accepts a manifest that lists sources, expected hashes, and size limits. It streams data through a bounded buffer to respect the t3.micro load guard and avoids repeated network calls.

Model selection follows the ordered fallback chain of cios-model, then gemini, then groq, then openrouter, then local. Each step records the chosen endpoint and the reason for any switch. The loader records every access in the journal and rejects any manifest that references mainnet endpoints, wallet keys, or live order formats. Output remains confined to test vectors and synthetic regimes.

Integration occurs through the existing vfs and procfs interfaces. The primitive exposes a single read handle that returns fixed-size batches. Host gate checks and unit tests must pass before any wider rollout. The design favors the smallest complete implementation that satisfies the recorded job outcomes for test_vectors and avoids classes of prior junk patches.
