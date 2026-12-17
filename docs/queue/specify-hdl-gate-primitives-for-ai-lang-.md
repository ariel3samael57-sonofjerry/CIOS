# Specify Hdl Gate Primitives For Ai Lang 

<!-- drafted by the CIOS dev queue (job #3363, model tier large); merged on green CI, reported -->
## Specify HDL gate primitives for AI lang EDA extension

CIOS version 0.99.0 maintains kernel sources under the kernel directory for freestanding C11 builds across supported architectures. The file kernel/det3_gate.c supplies a gate function accepting path, revision, and hash inputs. This forms a base for language capability definitions in an EDA extension for AI lang. All work remains restricted to paper or testnet contexts with no mainnet, wallets, keys, or live operations permitted. Model selection follows the cios-model primary path with ordered fallbacks to gemini, groq, openrouter, and local execution. Related kernel files such as kernel/evolve.c, kernel/fitness.c, and kernel/paper_fitness.c provide evaluation patterns that can inform primitive behavior. Changes stay additive, require green CI status before merge, and produce only minimal unified diffs that apply cleanly. The resulting specification document stays within 120 to 300 words using plain ASCII punctuation and factual statements only.
