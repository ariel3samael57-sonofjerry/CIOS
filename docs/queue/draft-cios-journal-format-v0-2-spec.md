# Draft Cios Journal Format V0 2 Spec

<!-- drafted by the CIOS dev queue (job #14701, model tier large); merged on green CI, reported -->
## Draft CIOS journal format v0.2 spec

The CIOS journal format version 0.2 establishes a minimal structured logging contract limited to paper and testnet use. Entries record kernel events from modules such as journal.c, syscall_journal.c, and related components without any mainnet activity, real wallets, keys, secrets, or live trading references. The implementation relies on cios-model with the ordered fallback of gemini, groq, openrouter, and local execution when needed.

Journal records must contain real functional logic in the target rather than stubs, comments, or scaffolding. Required evidence includes tests that fail before the change and pass afterward, plus confirmation of host gate approval and green CI status. All modifications remain additive, follow unified diff rules that apply cleanly, and avoid unnecessary expansion. The format supports traceability for scheduler outcomes and fitness metrics while staying within documented word and punctuation limits for documentation files.
