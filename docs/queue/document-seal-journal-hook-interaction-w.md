# Document Seal Journal Hook Interaction W

<!-- drafted by the CIOS dev queue (job #2090, model tier large); merged on green CI, reported -->
## Document SEAL journal hook interaction with Skynet kernel

The SEAL journal hook defines the interface contract for existing logging paths in the Skynet kernel. Kernel sources route event records through journal.c lines storage and observe.c ring buffers before reaching evolve.c processing. All paths enforce paper or testnet restrictions exclusively. No mainnet activity, real wallets, keys, secrets, or live orders are allowed at any stage. The contract specifies cios-model invocation with the ordered fallback chain of gemini, groq, openrouter, and local execution when prior options are unavailable. Components including kernel.c, shell.c, and service.c submit entries via this hook to preserve sequence integrity. Changes remain additive only, with merges gated on green CI results. The design aligns with recorded scheduler scores favoring test_vectors and milestone tasks while avoiding any deletion or overwrite of drive contents. This contract supports reproducible logging without introducing redundant calls or external dependencies.
