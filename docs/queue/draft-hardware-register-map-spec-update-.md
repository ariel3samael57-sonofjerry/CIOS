# Draft Hardware Register Map Spec Update 

<!-- drafted by the CIOS dev queue (job #3074, model tier mid); merged on green CI, reported -->
## Draft hardware register map spec update for Skynet M1

The hardware register map specification receives an update to support Skynet M1 within the CIOS kernel. This revision follows the structure and access patterns of the existing register map reader. New entries cover base addresses, offset tables, and control fields for model selection logic. Primary path uses cios-model with the ordered fallback of gemini followed by groq, then openrouter, and finally local execution. All activity stays limited to paper and testnet contexts with no mainnet exposure or live resources. The document remains additive and requires the register reader to stay unchanged until CI validation passes. Field definitions address status flags, command staging, and buffer sizing for low overhead on supported architectures. Validation steps reference the current reader implementation to confirm offset alignment and access widths before any further changes.
