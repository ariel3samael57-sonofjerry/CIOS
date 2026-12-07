# Draft Units Aware Calculator Spec For Ai

<!-- drafted by the CIOS dev queue (job #3167, model tier mid); merged on green CI, reported -->
## Draft units-aware calculator spec for AI lang testnet contracts

This research document outlines a units-aware calculator for future smart-contract engineering tools on the CIOS testnet. The calculator processes numeric values with explicit unit tags such as seconds, bytes, or tokens. It rejects mismatched units during addition or multiplication and converts compatible units before arithmetic. All operations remain confined to paper or testnet environments with no mainnet exposure or live assets.

The design calls for cios-model as primary inference with an ordered fallback to gemini, groq, openrouter, and finally a local instance. Each stage records latency and token count so later runs can select the shortest viable path. Output stays under 300 words per query and uses only plain ASCII text.

Validation occurs through repeated test vectors that compare expected versus observed results for unit conversion and overflow detection. Failures trigger immediate diagnosis rather than repeated identical attempts. The resulting specification supports incremental addition to existing kernel documentation without altering source files or introducing new dependencies.
