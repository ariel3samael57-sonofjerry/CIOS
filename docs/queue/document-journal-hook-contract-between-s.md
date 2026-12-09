# Document Journal Hook Contract Between S

<!-- drafted by the CIOS dev queue (job #5326, model tier large); merged on green CI, reported -->
## Document journal hook contract between Skynet and SEAL

This section records integration research on the journal hook contract that links Skynet scheduling with SEAL verification layers. The contract defines entry points for logging job outcomes, milestone status, and fitness scores without altering kernel sources. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Research focuses on sequence-numbered event rings and claimable job states. Hooks must report success or failure counts, scheduler scores, and regime indicators while preserving additive-only drive semantics. The design requires that every logged entry earns its place through minimal fields and avoids redundant calls. Fallback model chains begin with cios-model, then proceed through gemini, groq, openrouter, and local instances only when prior paths are unavailable.

Host-gate validation and test passage remain mandatory before any wider application. The contract therefore specifies clear hand-off points for journal writes, ensuring that changes stay confined to documentation until all gates confirm readiness. This approach reduces waste and supports repeatable verification across documented milestones.
