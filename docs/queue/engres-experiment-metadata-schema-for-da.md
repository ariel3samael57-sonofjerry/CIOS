# Engres Experiment Metadata Schema For Da

<!-- drafted by the CIOS dev queue (job #12689, model tier large); merged on green CI, reported -->
## ENGRES: Experiment metadata schema for dataset tooling in SEAL

ENGRES defines a compact metadata schema for naming experiment features inside the SEAL research kit. The schema records dataset identifiers, feature vectors, regime labels, and fitness metrics while remaining strictly paper or testnet scoped. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Implementation uses the cios-model inference path with ordered fallback to gemini, groq, openrouter, and local execution. All calls stay inside the documented test harness. Real logic must reside in the target file; stubs, comment-only changes, or scaffolding are rejected. Acceptance requires tests that fail before the edit and pass after, plus host gate and CI green. Evidence consists of captured test output together with the exact unified diff that produced the result.

The schema fields are limited to those needed for dimensional checks performed by engres.c. Each entry stores a short name, type tag, and optional constraint string. Additions follow the additive-only rule for Drive contents and must keep total line count minimal. Changes are merged only after CI reports green status.
