# Generate Paper Backtest Report On 2026 F

<!-- drafted by the CIOS dev queue (job #11813, model tier large); merged on green CI, reported -->
## Generate paper backtest report on 2026 flash-crash clusters

This section documents the workflow for a historical volatility study of 2026 flash-crash clusters using only paper or testnet data. The process begins by invoking cios-model with the fallback chain gemini, then groq, then openrouter, then local. All steps remain confined to kernel sources in kernel/ and avoid any mainnet, wallet, or live-order references.

Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests are required to fail without the modification and pass after it. Host gate checks plus full CI must report green before any merge. Evidence consists of captured test output together with the exact unified diff that produced the result.

The document records the sequence of calls, the observed failure modes on the initial run, and the minimal adjustments that satisfied the acceptance criteria. Only additive updates to docs/ are permitted. Every sentence stays within plain ASCII punctuation and omits code fences. The resulting report supplies the concrete test output and diff needed for later verification.
