# Draft Spec For Matrix Inversion In Skyne

<!-- drafted by the CIOS dev queue (job #2351, model tier tiny); merged on green CI, reported -->
## Draft spec for matrix inversion in Skynet numerics

This document addresses the numerics capability gap that blocks linear algebra applications in Skynet. The work remains limited to paper studies and testnet environments. No mainnet activity, wallets, keys, or live services are involved at any stage.

The implementation plan calls for cios-model as the primary engine. When that path is unavailable the fallback sequence is gemini, followed by groq, then openrouter, and finally a local instance. Each step in the chain is selected only after the prior option returns an error or timeout.

Matrix inversion routines will be added inside the existing numerics module. Input validation will reject singular or ill-conditioned matrices before any arithmetic begins. Results will be cross-checked against reference vectors to confirm correctness. All changes will be recorded as additive patches that preserve prior file contents.

Development follows the recorded practice of preferring a mid-tier remote model over immediate local execution when recent outputs have shown low utility. The resulting specification will stay within the required length and use only plain punctuation.
