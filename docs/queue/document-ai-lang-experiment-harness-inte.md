# Document Ai Lang Experiment Harness Inte

<!-- drafted by the CIOS dev queue (job #16058, model tier large); merged on green CI, reported -->
## Document AI lang experiment harness interface for gap reporting

The AI lang experiment harness provides a controlled interface for gap reporting during engineering research on the CIOS kernel. All activity remains restricted to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live-start commands are permitted at any stage.

The harness invokes cios-model through an explicit fallback chain: gemini first, followed by groq, then openrouter, and finally a local instance. Each call records model identity, prompt size, response tokens, and any detected gaps in target logic. Gap reports include only measurable differences between expected and observed behavior.

Acceptance requires real logic changes inside the target file. Stubs, comment-only edits, or scaffolding diffs are rejected. Tests must fail before the change and pass after it. Host gate checks and full CI runs must both complete green. Evidence consists of captured test output plus the exact unified diff that produced the result.

The interface exposes functions for submitting experiment jobs, retrieving gap summaries, and validating fallback paths. All outputs stay within the documented word and punctuation limits to ensure consistent ledger tracking.
