# Add Experiment Metadata Schema To Cios R

<!-- drafted by the CIOS dev queue (job #4515, model tier large); merged on green CI, reported -->
## Add experiment metadata schema to CIOS research kit doc

The update introduces a tooling contract for dataset and metrics handling inside the CIOS research kit. All work remains limited to paper or testnet environments with no mainnet activity, real wallets, keys, secrets, or live starts permitted. The cios-model runs under a fixed fallback chain that begins with gemini, continues to groq, then openrouter, and ends with a local instance when prior options are unavailable. 

Changes stay small and testable through local commits only. No push or merge occurs before the 2026-12-01 06:00 ET cutoff. The schema addition records experiment identifiers, metric definitions, and dataset provenance fields so that later analysis jobs can reference them without ambiguity. Existing kernel sources in the kernel directory supply the baseline for any supporting freestanding C11 utilities that may later validate the stored metadata. The resulting document section stays between 120 and 300 words, uses plain ASCII punctuation, and contains no code fences.
