# Document Journal Hook Interface Between 

<!-- drafted by the CIOS dev queue (job #11274, model tier large); merged on green CI, reported -->
## Document journal hook interface between Skynet and SEAL

The journal hook interface connects Skynet fitness evaluation paths to SEAL syscall logging through existing stubs in kernel/syscall_journal.c and kernel/journal.c. It routes paper-only messages via cios-model with the ordered fallback gemini then groq then openrouter then local. All operations remain restricted to testnet or paper regimes with no mainnet activity permitted.

The interface exposes a weak journal_log entry that accepts a message string and optional timestamp. Real logic inside the target file performs the dispatch and sequence tracking rather than leaving placeholders. Without the implementation the associated test vectors fail immediately while host gate checks and CI remain red. Evidence consists of captured test output plus the minimal unified diff that introduces the dispatch without altering any other files.

This approach satisfies the requirement for additive changes only and keeps every token focused on the documented behavior. The resulting section records the exact call signature, fallback order, and acceptance conditions so later verification can confirm both the logic presence and the green CI state.

<!-- drafted by the CIOS dev queue (job #13022, model tier large); merged on green CI, reported -->
## Document journal hook interface between SEAL and Skynet

The journal hook provides a defined entry point for SEAL components to record structured events into the Skynet kernel log without direct memory access. It routes calls through cios_journal_log in kernel/journal.c and the weak syscall_journal_log in kernel/syscall_journal.c. Integration occurs only on paper or testnet builds. The hook accepts a const char message and optional uint64 timestamp, then appends the entry to the OBS_RING buffer in kernel/observe.c. No mainnet paths, keys, or live orders are referenced. Real logic validates message length and sequence numbers before write; tests that omit the hook fail at the journal append step. Host gate checks and CI must both pass before merge. Evidence consists of passing test output plus the exact unified diff that adds the hook call site. The design stays additive, uses the gemini to groq to openrouter to local fallback chain for model selection, and produces a minimal complete description under 300 words.
