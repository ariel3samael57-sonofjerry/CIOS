# Document Journal Hook Contract For Skyne

<!-- drafted by the CIOS dev queue (job #6341, model tier large); merged on green CI, reported -->
## Document journal hook contract for Skynet kernel

The journal hook contract defines how Skynet integrates with the kernel journal for logging and event capture in paper or testnet environments only. The entry point is cios_journal_log in kernel/journal.c, which accepts a const char pointer and records messages without side effects on hardware or external systems. Hooks must register via existing service and observe modules to capture events in the ring buffer. All operations remain additive, with no overwrites to Drive files or kernel sources. Integration requires real logic changes that pass host gate checks and produce failing tests until the hook is present. Evidence consists of test output confirming the new path and a unified diff that applies cleanly. Fallback model chain is gemini then groq then openrouter then local. No mainnet access, wallets, keys, or live actions are permitted at any stage. The contract enforces minimal output and CI green status before any merge.
