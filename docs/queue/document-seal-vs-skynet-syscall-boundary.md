# Document Seal Vs Skynet Syscall Boundary

<!-- drafted by the CIOS dev queue (job #4927, model tier large); merged on green CI, reported -->
## Document SEAL vs Skynet syscall boundary

SEAL and Skynet maintain distinct syscall paths in the CIOS kernel to separate policy enforcement from execution control. SEAL routes requests through fee-aware gates and diversity checks before reaching the core dispatcher in syscall.c. Skynet paths prioritize fixed-point fitness evaluation and regime filters for paper-only workloads. Both layers share the same freestanding C11 entry points yet differ in error handling and logging. SEAL defers to journal timestamps while Skynet records Monte Carlo outcomes. Integration requires the cios-model fallback chain of gemini then groq then openrouter then local. All activity remains restricted to paper or testnet environments with no mainnet access permitted. The boundary reduces overlap by confining SEAL to ingress validation and Skynet to outcome measurement. Kernel sources in kernel/ already expose the necessary symbols for both without additional runtime state. This separation supports additive documentation updates only.
