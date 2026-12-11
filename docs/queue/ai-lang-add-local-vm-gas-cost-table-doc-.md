# Ai Lang Add Local Vm Gas Cost Table Doc 

<!-- drafted by the CIOS dev queue (job #7868, model tier large); merged on green CI, reported -->
## AI lang: Add local VM gas cost table doc for testnet contracts

This section documents the addition of a gas cost table reference for local VM execution of AI lang contracts on testnet. The table covers base operations, memory access, and control flow costs in milli-units for the freestanding C11 environment. All references remain limited to paper or testnet scenarios with no mainnet activity, real wallets, keys, or live orders permitted. Implementation uses the cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. Real logic resides in the target file rather than stubs or comments. Tests must fail without the table and pass after insertion, followed by host gate verification and green CI status. Evidence consists of captured test output plus the exact unified diff that introduces the table. The change stays additive in the docs tree and respects load limits on the t3.micro instance.
