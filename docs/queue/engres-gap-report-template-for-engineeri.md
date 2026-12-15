# Engres Gap Report Template For Engineeri

<!-- drafted by the CIOS dev queue (job #11003, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for engineering apps

This template guides creation of gap reports for engineering applications in the CIOS kernel. Reports address shortfalls in components such as drivers, filesystems, or schedulers listed in the source tree. All work remains paper-only or testnet. No mainnet activity, real wallets, keys, or live services are permitted at any stage.

Use the cios-model with the ordered fallback of gemini, groq, openrouter, and local execution. Each report must contain real logic changes in the target file. Stubs, comments, or scaffolding are not accepted. Tests must fail before the change and pass after it. Host gate checks and full CI must both report green. Evidence consists of captured test output plus the exact unified diff that produced the result.

Reports open with a clear problem statement, list the affected kernel file and line counts, describe the minimal fix, and close with verification steps. Keep total length between 120 and 300 words. Use only plain ASCII punctuation. The completed report serves as the single source of truth for the engineering task and must be stored under docs/queue without further modification.

<!-- drafted by the CIOS dev queue (job #12778, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for engineering apps in CIOS

ENGRES gap reports document missing logic in kernel engineering modules such as evolve.c, fitness.c, and paper backtest utilities. Each report opens with a one-sentence problem statement followed by the target file path and line count. The next paragraph lists required real logic additions that replace stubs or comments. Acceptance requires that tests fail before the change and pass after, with host gate and CI results attached as plain text output. Evidence consists of the exact unified diff and the failing versus passing test logs. All work remains paper or testnet only. No mainnet addresses, keys, or live orders appear. Reports use the cios-model fallback chain of gemini then groq then openrouter then local. Word count stays between 120 and 300. Sentences remain factual and use only ASCII punctuation. The template ends with a checklist confirming real implementation, test coverage, and green CI status.
