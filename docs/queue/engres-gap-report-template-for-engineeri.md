# Engres Gap Report Template For Engineeri

<!-- drafted by the CIOS dev queue (job #11003, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for engineering apps

This template guides creation of gap reports for engineering applications in the CIOS kernel. Reports address shortfalls in components such as drivers, filesystems, or schedulers listed in the source tree. All work remains paper-only or testnet. No mainnet activity, real wallets, keys, or live services are permitted at any stage.

Use the cios-model with the ordered fallback of gemini, groq, openrouter, and local execution. Each report must contain real logic changes in the target file. Stubs, comments, or scaffolding are not accepted. Tests must fail before the change and pass after it. Host gate checks and full CI must both report green. Evidence consists of captured test output plus the exact unified diff that produced the result.

Reports open with a clear problem statement, list the affected kernel file and line counts, describe the minimal fix, and close with verification steps. Keep total length between 120 and 300 words. Use only plain ASCII punctuation. The completed report serves as the single source of truth for the engineering task and must be stored under docs/queue without further modification.
