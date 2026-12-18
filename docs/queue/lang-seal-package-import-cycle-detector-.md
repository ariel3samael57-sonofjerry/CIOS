# Lang Seal Package Import Cycle Detector 

<!-- drafted by the CIOS dev queue (job #5542, model tier large); merged on green CI, reported -->
## LANG: SEAL package import cycle detector spec

This language feature adds static detection of import cycles inside SEAL packages for the CIOS kernel. The detector runs during package load in the shell and compiler paths. It records directed edges between package identifiers and reports any cycle found before any code executes. Detection stays limited to freestanding C11 sources in kernel/ and uses only existing callgraph and symbol tables.

The design targets paper and testnet environments exclusively. No mainnet interaction, live orders, or external keys are involved. Implementation prefers the cios-model path with ordered fallback to gemini, groq, openrouter, and local execution when prior steps are unavailable. Output remains a single plain-text report listing the cycle or confirming absence.

The feature integrates with existing journal and observe modules for logging. It avoids new heap allocations on the hot path and reuses the fixed-size ring buffer already present. Changes follow additive-only rules for Drive files and require green CI before merge. The detector counts as a minimal extension that solves the cycle problem once without repeated traversals or redundant symbol walks.
