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
