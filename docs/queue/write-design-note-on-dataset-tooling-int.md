# Write Design Note On Dataset Tooling Int

<!-- drafted by the CIOS dev queue (job #15900, model tier large); merged on green CI, reported -->
## Design Note on Dataset Tooling Interface in AI Lang

This note outlines the dataset tooling interface for experiment capability research inside the CIOS kernel. The interface supports loading, labeling, and walk-forward validation of paper datasets only. All operations remain restricted to testnet or simulated environments with no mainnet access, live orders, or external keys permitted.

The design uses cios-model with an explicit fallback chain of gemini followed by groq, openrouter, and local execution. Each stage returns structured records that feed directly into kernel-side functions such as triple_barrier labeling and batch_walkforward. Real logic must reside in the target module; comment-only or scaffolding changes are rejected.

Acceptance requires tests that fail without the interface change, followed by host gate verification and green CI. Evidence consists of captured test output plus the minimal unified diff that introduces the working implementation. The interface exposes only the necessary entry points for dataset ingestion and regime filtering while preserving the existing heap and scheduler constraints.
