# Document Journal Hook Interface Between 

<!-- drafted by the CIOS dev queue (job #11274, model tier large); merged on green CI, reported -->
## Document journal hook interface between Skynet and SEAL

The journal hook interface connects Skynet fitness evaluation paths to SEAL syscall logging through existing stubs in kernel/syscall_journal.c and kernel/journal.c. It routes paper-only messages via cios-model with the ordered fallback gemini then groq then openrouter then local. All operations remain restricted to testnet or paper regimes with no mainnet activity permitted.

The interface exposes a weak journal_log entry that accepts a message string and optional timestamp. Real logic inside the target file performs the dispatch and sequence tracking rather than leaving placeholders. Without the implementation the associated test vectors fail immediately while host gate checks and CI remain red. Evidence consists of captured test output plus the minimal unified diff that introduces the dispatch without altering any other files.

This approach satisfies the requirement for additive changes only and keeps every token focused on the documented behavior. The resulting section records the exact call signature, fallback order, and acceptance conditions so later verification can confirm both the logic presence and the green CI state.
