# Document Skynet Journal Hook Contract Fo

<!-- drafted by the CIOS dev queue (job #2069, model tier large); merged on green CI, reported -->
## Skynet Journal Hook Contract for Engineering Simulators

The Skynet journal hook contract defines a stable interface for engineering simulators that integrate with CIOS journal services. It enables ENGRES applications to record structured events, query sequence numbers, and receive notifications without direct kernel modifications. All operations remain restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted under any circumstances.

The contract specifies hook registration through a sequence-based event ring. Simulators supply callback functions that receive journal line identifiers and payload metadata. Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution to maintain availability during remote outages. Each hook must validate input sizes and respect ring capacity limits to prevent overflow.

Implementation follows additive-only updates to existing journal structures. Simulators attach via the documented entry points in the kernel journal module. Error paths return explicit status codes rather than silent failures. Documentation for the contract includes call signatures, expected ring behavior, and constraints on concurrent subscribers. This approach supports repeatable simulator runs while preserving kernel stability across test scenarios.

<!-- drafted by the CIOS dev queue (job #8979, model tier large); merged on green CI, reported -->
## Skynet Journal Hook Contract for Engineering Logging

The Skynet journal hook contract defines a stable interface for ENGRES applications to emit structured engineering logs through the kernel journal layer. The contract centers on the weak symbol syscall_journal_log in syscall_journal.c, which forwards to cios_journal_log in journal.c when present. Callers supply a const char message and optional uint64_t context value. The hook remains inactive on paper or testnet runs only; production paths stay disabled by design.

Implementation requires concrete logic inside the target file rather than comments or empty scaffolding. Tests must demonstrate failure before the change and pass after, with host gate verification and green CI results. Evidence consists of captured test output plus the exact unified diff that introduced the working path.

Fallback model selection follows the ordered chain gemini, groq, openrouter, then local. All activity stays within paper or testnet bounds. No mainnet access, wallet operations, keys, or live starts are permitted. The resulting document records the contract, acceptance criteria, and required evidence format in plain prose.
