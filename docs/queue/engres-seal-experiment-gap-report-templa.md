# Engres Seal Experiment Gap Report Templa

<!-- drafted by the CIOS dev queue (job #6911, model tier large); merged on green CI, reported -->
## ENGRES: SEAL experiment gap report template for missing matrix ops

This template guides closure of gaps in matrix operations for SEAL experiments under CIOS 0.99.0. All work remains paper-only or testnet. No mainnet activity, wallets, keys, or live orders occur at any stage. The cios-model processes the report first, with fallback to gemini, groq, openrouter, and local only if prior steps time out.

A complete report identifies the exact missing operation, states the target file in kernel/, and lists required real logic additions. It includes tests that currently fail without the change and pass after. Evidence consists of host gate results, CI output showing green status, and the precise diff that introduced the logic.

Reports follow the 100-450 word limit, begin with a level-two heading, and use only plain ASCII. They avoid any scaffolding, comment-only edits, or stub functions. Each submission records the model chain used and confirms that tests exercise the new matrix paths directly. Acceptance requires both the failing test evidence before the edit and the passing run after, plus confirmation that the unified diff applies cleanly.
