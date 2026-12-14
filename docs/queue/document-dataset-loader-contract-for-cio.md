# Document Dataset Loader Contract For Cio

<!-- drafted by the CIOS dev queue (job #10196, model tier large); merged on green CI, reported -->
## Document dataset loader contract for CIOS experiment tooling

The dataset loader contract defines a minimal interface for ingesting research data into CIOS experiment tooling. It supports STEM research kit development under paper or testnet constraints only. No mainnet access, real wallets, keys, secrets, or live trading paths are permitted at any layer.

The contract requires a single entry point that accepts a path string and returns a validated buffer with size metadata. Implementation must reside in the target module with executable logic rather than placeholders. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local only when prior stages are unavailable.

Acceptance criteria demand that tests fail in the absence of the change, that the host gate passes, and that CI reports green status. Evidence consists of captured test output paired with the applied diff. All modifications remain additive and respect load limits on constrained hardware. The loader avoids redundant calls and produces the smallest complete result that satisfies the contract.
