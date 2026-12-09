# Engres Draft Spec For Dimensional Analys

<!-- drafted by the CIOS dev queue (job #4837, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for dimensional-analysis checker in AI lang for physics sims
The dimensional analysis checker closes units capability gaps for engineering applications in physics simulations. It runs under paper or testnet conditions exclusively with no mainnet activity or live assets permitted. Development follows CIOS practices of small local changes and green CI before any merge. The checker employs cios-model with fallback sequence gemini then groq then openrouter then local execution. Kernel sources remain in kernel/ under freestanding C11 rules. Integration targets components such as kernel/learn.c for training data and kernel/evolve.c for simulation loops. Validation uses documented test vectors that hold the highest scheduler scores among job kinds. Output stays factual and within bounds using plain ASCII punctuation. The spec prioritizes additive drive updates only and avoids any overwrite of existing files. This approach maintains minimal diffs while addressing the identified engineering gap in AI language support for dimensional checks.

<!-- drafted by the CIOS dev queue (job #5087, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for dimensional-analysis units in SEAL

ENGRES defines a minimal extension to SEAL for compile-time dimensional units. The feature closes language gaps that block engineering applications on the CIOS kernel. Units attach to numeric literals and expressions without runtime cost. Type checking rejects mismatched dimensions at compile time. The design stays within freestanding C11 constraints used by kernel sources such as kernel/cc.c and kernel/shell.c.

Implementation follows additive-only changes. New syntax appears only in the compiler front end. No existing kernel files are overwritten. Validation occurs through the documented test_vectors path before any wider merge. Paper and testnet environments only are permitted. No mainnet, live wallets, or keys are referenced.

The fallback chain for model-assisted generation is cios-model, then gemini, groq, openrouter, and local. Each step runs only after the prior host gate and unit tests pass. The spec limits itself to scalar and vector quantities needed for control loops and device drivers. Future extensions remain outside this draft. Total surface area stays small to satisfy load-guard and CI rules.
