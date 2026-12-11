# Skynet Kernel Syscall Doc Update For Jou

<!-- drafted by the CIOS dev queue (job #7205, model tier large); merged on green CI, reported -->
## Skynet kernel syscall doc update for journal

The update clarifies the language interface for kernel syscalls that interact with the journal subsystem. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live-start commands are permitted at any stage. The implementation relies on the cios-model with an explicit fallback chain of gemini followed by groq, then openrouter, and finally local execution when prior options are unavailable.

Acceptance requires genuine logic changes inside the target files rather than stubs, comments, or scaffolding. Tests must demonstrate failure before the modification and success afterward. Both host gate verification and full CI runs must complete with green status. Evidence consists of captured test output together with the precise diff that produced the passing result. The document records these constraints and the measured outcomes to maintain traceability across future iterations.
