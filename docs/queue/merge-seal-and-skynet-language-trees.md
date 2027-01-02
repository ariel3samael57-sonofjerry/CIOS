# Merge Seal And Skynet Language Trees

<!-- drafted by the CIOS dev queue (job #8471, model tier mid); merged on green CI, reported -->
## Merge SEAL and Skynet Language Trees

The SEAL and Skynet language trees currently share parsing infrastructure but diverge in semantic analysis and code generation. A human decision is required to define role separation: SEAL targets contract verification and formal proof emission, while Skynet targets kernel syscall synthesis and runtime policy enforcement. This decision must be recorded before any merge proceeds.

The merge plan uses cios-model with the fallback chain gemini, groq, openrouter, then local. Each backend receives the same prompt containing the current AST definitions, type rules, and the role-separation decision. The first backend that returns a complete, type-correct diff wins. Timeouts trigger immediate failover to the next backend without extending the call.

Acceptance criteria: the merged tree must contain real logic - no stubs, comment-only placeholders, or scaffolding diffs. Tests in kernel/self_evolve.c and kernel/evolve.c must fail before the change and pass after. The host gate (cios-cc compilation, static analysis, and QEMU boot) must report green. CI must pass on the same configuration used for release candidates.

Evidence required: the unified diff showing the merged AST, type checker, and code generator changes; test output demonstrating the before-fail after-pass behavior; and CI log excerpt showing green status. All artifacts are paper or testnet only - no mainnet, no real wallets, no keys, no secrets, no start-live.
