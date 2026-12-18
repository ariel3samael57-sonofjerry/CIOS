# Document Gap Report Workflow For Enginee

<!-- drafted by the CIOS dev queue (job #15972, model tier large); merged on green CI, reported -->
## Document gap report workflow for engineering apps in CIOS languages

This workflow identifies missing coverage in engineering applications built for CIOS languages. It follows the referenced strategy document at every step. All activity remains paper or testnet only. No mainnet activity, real wallets, keys, secrets, or live starts are permitted.

The process begins by invoking cios-model. On failure it falls back first to gemini, then groq, then openrouter, and finally a local instance. Each invocation produces a gap report that lists absent logic, untested paths, and required evidence.

Acceptance requires real logic placed in the target file. Stubs, comment-only changes, or scaffolding diffs are rejected. Tests must fail before the change and pass after it. Host gate checks and CI must both report green. Evidence consists of the failing test output, the passing test output, and the exact diff that produced the improvement.

Reports are stored only in additive Drive locations. Every claim is verified against source lines before inclusion. The workflow ends when the gap list is empty and all acceptance items are satisfied.
