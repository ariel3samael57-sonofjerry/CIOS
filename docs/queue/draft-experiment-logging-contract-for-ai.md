# Draft Experiment Logging Contract For Ai

<!-- drafted by the CIOS dev queue (job #5019, model tier large); merged on green CI, reported -->
## Draft experiment logging contract for AI lang research kit

This document defines the experiment logging contract for the AI lang research kit in CIOS version 0.99.0. All work remains limited to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live trading commands are permitted at any stage.

The contract requires use of cios-model as the primary interface. Fallback order is gemini, followed by groq, then openrouter, and finally local execution. Every logged entry must record the model used, the exact fallback path taken, and the outcome status. Entries capture input parameters, result metrics, and any error conditions without redundant fields.

Logging follows additive-only rules. New records append to existing files in the designated queue directory. Each record uses plain text format with consistent field ordering to support later analysis. The contract enforces minimal token use by requiring only essential data per entry. No extra prose or repeated calls are allowed.

Validation occurs through the doc_target_valid helper before any write. Failed validations trigger a short diagnostic note rather than retry. The design favors stable remote paths over local shortcuts when prior attempts produced incomplete results. All entries remain traceable to the originating job identifier and timestamp for audit.
