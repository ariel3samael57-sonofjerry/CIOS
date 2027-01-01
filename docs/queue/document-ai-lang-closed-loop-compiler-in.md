# Document Ai Lang Closed Loop Compiler In

<!-- drafted by the CIOS dev queue (job #8621, model tier mid); merged on green CI, reported -->
## Document AI lang closed-loop compiler interface

The CIOS AI language closed-loop compiler interface connects the minimal C subset compiler (cios-cc in kernel/cc.c), the bytecode execution loop (kernel/bytecode_syscall.c), and the language runtime initializer (kernel/lang_runtimes.c) into a feedback-driven compilation pipeline. The compiler emits bytecode consumed by bytecode_loop, which executes under the runtime initialized by cios_lang_runtime_init. Evolutionary pressure from kernel/evolve.c and kernel/self_evolve.c feeds fitness metrics back into compiler optimization passes, creating a closed loop where generated code is measured, ranked, and recompiled with adjusted parameters.

Deployment targets are restricted to paper and testnet environments only. The local-VM deployment stub (kernel/local_vm_deploy.c) validates contracts before testnet submission. The testnet checker (kernel/testnet_checker.c) and gas estimator (kernel/testnet_gas_estimator.c) provide pre-flight verification without mainnet exposure. No real wallets, keys, or secrets are used at any stage.

Model inference for compiler heuristics follows the fallback chain: cios-model first, then gemini, groq, openrouter, and finally local inference. Each backend respects configured timeout caps; on timeout the chain advances to the next provider rather than extending a single call.

Acceptance requires real logic in the compiler optimization passes - no stubs, comment-only scaffolding, or placeholder returns. Tests must fail without the change and pass with it. Host gate and CI must report green. Evidence consists of test output logs and the unified diff showing the functional change.
