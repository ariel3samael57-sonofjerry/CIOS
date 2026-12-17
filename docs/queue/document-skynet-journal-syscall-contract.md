# Document Skynet Journal Syscall Contract

<!-- drafted by the CIOS dev queue (job #15165, model tier large); merged on green CI, reported -->
## Document Skynet journal syscall contract for kernel extensions

The Skynet journal syscall contract defines a weak-linked logging interface for kernel extensions in CIOS 0.99.0. Extensions register via syscall_journal_log to emit timestamped entries that the journal layer records without altering core scheduler or memory paths. The contract requires a const char pointer for the message and an optional uint64 timestamp field supplied by sys_journal_timestamp. All operations remain confined to paper or testnet environments. No mainnet activity, wallet access, or live keys are permitted at any stage. The interface supports fallback model chains beginning with cios-model, then gemini, groq, openrouter, and local execution when remote endpoints are unavailable. Real logic must reside in the target implementation so that tests fail in its absence. Host gate checks and CI must pass before any merge. Evidence consists of passing test output together with the exact unified diff that introduced the change.
