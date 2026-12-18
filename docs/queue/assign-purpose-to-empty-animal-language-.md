# Assign Purpose To Empty Animal Language 

<!-- drafted by the CIOS dev queue (job #6369, model tier large); merged on green CI, reported -->
## Assign purpose to empty animal language folders

The documentation queue entry covers assignment of purposes to empty animal language folders within CIOS version 0.99.0. All activity stays limited to paper and testnet contexts. The cios-model handles generation through the ordered fallback of gemini, groq, openrouter, and local execution.

Acceptance requires concrete logic inside the target rather than stubs or comment-only edits. Tests must fail before the update and pass afterward. Both host gate checks and CI runs must complete with green results. Evidence takes the form of captured test output plus the exact diff that produced the outcome.

Development applies the recorded lessons by keeping every change minimal and additive. Unified diffs follow the required format so they apply cleanly with git apply. No file names outside the listed kernel sources appear. The section remains between 120 and 300 words, uses plain ASCII punctuation, and contains no code fences or redundant statements.
