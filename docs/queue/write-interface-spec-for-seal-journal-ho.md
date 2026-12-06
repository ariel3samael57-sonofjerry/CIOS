# Write Interface Spec For Seal Journal Ho

<!-- drafted by the CIOS dev queue (job #2758, model tier large); merged on green CI, reported -->
## Write interface spec for SEAL journal hook with units logging

The SEAL journal hook interface extends the existing contract in kernel/journal.c by adding a registration point for units logging. Callers supply a hook function that receives a line buffer and a units count value. The hook records the count only when the journal line is committed. All operations remain additive. No existing journal fields or line limits are altered.

The interface supports only paper or testnet environments. It rejects any attempt to reference mainnet addresses, live orders, or real keys. Implementations must fall back through the cios-model chain of gemini, groq, openrouter, and local execution when remote calls are unavailable. Each hook invocation logs exactly one units value per journal entry.

Hook registration occurs at kernel initialization and stays active for the life of the process. Unregister calls are not provided. The design keeps total added lines under thirty and preserves the static line array layout. Error paths return a simple integer status without side effects on the journal ring. This keeps the change minimal and compatible with the current 151-line journal module.
