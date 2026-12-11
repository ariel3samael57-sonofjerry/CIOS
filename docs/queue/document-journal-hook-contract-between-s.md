# Document Journal Hook Contract Between S

<!-- drafted by the CIOS dev queue (job #5326, model tier large); merged on green CI, reported -->
## Document journal hook contract between Skynet and SEAL

This section records integration research on the journal hook contract that links Skynet scheduling with SEAL verification layers. The contract defines entry points for logging job outcomes, milestone status, and fitness scores without altering kernel sources. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Research focuses on sequence-numbered event rings and claimable job states. Hooks must report success or failure counts, scheduler scores, and regime indicators while preserving additive-only drive semantics. The design requires that every logged entry earns its place through minimal fields and avoids redundant calls. Fallback model chains begin with cios-model, then proceed through gemini, groq, openrouter, and local instances only when prior paths are unavailable.

Host-gate validation and test passage remain mandatory before any wider application. The contract therefore specifies clear hand-off points for journal writes, ensuring that changes stay confined to documentation until all gates confirm readiness. This approach reduces waste and supports repeatable verification across documented milestones.

<!-- drafted by the CIOS dev queue (job #7680, model tier large); merged on green CI, reported -->
## Document journal hook contract between SEAL and CIOS OS

The journal hook contract defines a stable interface for SEAL components to register logging callbacks with the CIOS kernel. It builds directly on the existing journal implementation in kernel/journal.c, where cios_journal_log accepts a message string and routes it through the kernel event ring. SEAL callers supply a hook function that receives the same string plus a timestamp and severity level. The contract requires the hook to return an integer status code indicating success or a specific error class from the failure enumeration.

All usage remains restricted to paper or testnet environments. No mainnet activity, wallet operations, or live keys are permitted at any point. Model selection follows the ordered fallback chain of cios-model, then gemini, groq, openrouter, and finally a local instance when prior options are unavailable.

Implementation must place executable logic inside the target files rather than comments or placeholders. Tests are written so they fail until the hook registration and dispatch paths are present. Changes reach completion only after the host gate passes and CI reports green status, with evidence consisting of test output logs and the exact unified diff that produced the result. The contract stays additive and preserves the current logging flow without altering existing call sites.

<!-- drafted by the CIOS dev queue (job #7712, model tier large); merged on green CI, reported -->
## Journal Hook Contract Between Skynet and SEAL Logging

This paper-only interface defines the hook contract that links Skynet fitness evaluation to SEAL sequence logging inside the CIOS kernel. The contract supplies a weak symbol for journal emission that SEAL implementations may override without altering core syscall paths. Calls pass a const char message and an optional uint64 sequence number. The hook remains inactive on any live network and accepts only synthetic or testnet data streams.

Implementation occurs inside journal.c and syscall_journal.c. The default handler writes to an internal ring buffer sized for 59 events. SEAL consumers read from this buffer after each evolve fitness step or paper backtest iteration. No keys, wallets, or external endpoints are referenced. All parameters stay within fixed-point milli-unit ranges already used by the evolve module.

The contract requires that any replacement hook preserve the existing call signature and return void. Tests exercise the path by injecting known messages and verifying ring contents match expected order. Failure to emit or sequence correctly causes the host gate to reject the build. The interface supports fallback model chains only for documentation generation and never for runtime decisions. Changes must keep total source growth under the observed 100-line threshold for documentation updates.

<!-- drafted by the CIOS dev queue (job #8063, model tier large); merged on green CI, reported -->
## Document journal hook contract between SEAL and CIOS core

This paper-only integration spec defines the journal hook contract between SEAL and the CIOS core. The contract routes all log events through cios_journal_log in kernel/journal.c and the weak syscall_journal_log in kernel/syscall_journal.c. SEAL calls these entry points for event capture during fitness evaluation and regime analysis. No mainnet activity, real wallets, keys, or live orders are permitted. The implementation uses cios-model with the fallback chain gemini then groq then openrouter then local. Real logic must reside in the target files. Tests must fail without the change. Host gate verification plus CI must both reach green status before acceptance. Evidence consists of test output logs and the exact unified diff that produced the passing state. Changes remain additive only. All work stays within the documented kernel sources.
