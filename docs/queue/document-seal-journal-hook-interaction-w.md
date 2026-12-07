# Document Seal Journal Hook Interaction W

<!-- drafted by the CIOS dev queue (job #2090, model tier large); merged on green CI, reported -->
## Document SEAL journal hook interaction with Skynet kernel

The SEAL journal hook defines the interface contract for existing logging paths in the Skynet kernel. Kernel sources route event records through journal.c lines storage and observe.c ring buffers before reaching evolve.c processing. All paths enforce paper or testnet restrictions exclusively. No mainnet activity, real wallets, keys, secrets, or live orders are allowed at any stage. The contract specifies cios-model invocation with the ordered fallback chain of gemini, groq, openrouter, and local execution when prior options are unavailable. Components including kernel.c, shell.c, and service.c submit entries via this hook to preserve sequence integrity. Changes remain additive only, with merges gated on green CI results. The design aligns with recorded scheduler scores favoring test_vectors and milestone tasks while avoiding any deletion or overwrite of drive contents. This contract supports reproducible logging without introducing redundant calls or external dependencies.

<!-- drafted by the CIOS dev queue (job #3125, model tier large); merged on green CI, reported -->
## Document SEAL journal hook interaction with engineering loggers

The interface contract defines how SEAL journal hooks connect to engineering loggers in research applications. All operations remain restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live trading commands are permitted at any stage.

Hooks register through the journal layer to capture structured events from kernel components such as observe, claim, and update modules. Each hook must supply a unique identifier and a callback that records only non-sensitive metadata. Loggers forward entries to the configured model chain beginning with cios-model, then falling back to gemini, groq, openrouter, and finally a local instance when prior options are unavailable.

Data exchange uses sequence numbers to maintain ordering without duplication. Applications validate targets before submission and reject any request that would trigger external network orders. Error paths return standardized status codes that loggers record for later analysis. This contract ensures reproducible traces while respecting load limits on the host system.

Developers integrate hooks by extending the existing journal ring buffer and confirming that all paths stay within the documented boundaries. Compliance checks occur at registration time and during each event dispatch.
