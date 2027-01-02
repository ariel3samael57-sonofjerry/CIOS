# Draft Web4 Research Note On Contract Sem

<!-- drafted by the CIOS dev queue (job #8851, model tier mid); merged on green CI, reported -->
## Draft Web4 research note on contract semantics

CIOS contracts execute as deterministic bytecode in a freestanding C11 kernel. The bytecode loop in kernel/bytecode_syscall.c interprets instructions without host dependencies. Contracts deploy only to testnet via kernel/local_vm_deploy.c which validates against kernel/testnet_checker.c and estimates gas through kernel/testnet_gas_estimator.c. Supply verification in kernel/supply_verify.c checks artifact integrity before deployment.

The deterministic gate kernel/det3_gate.c enforces three-way verification: policy hash, revision, and bytecode hash must align. This prevents drift between declared and executed semantics. Kernel/claim.c runs jobs once per slot with no retries, matching the no-waste principle.

Fitness evaluation in kernel/evolve.c uses fixed-point arithmetic: base fitness scaled by (1 - 0.05 * turnover) in milli-units. Kernel/paper_evolve_fitness.c and kernel/fitness_calmar.c provide paper-only metrics - Calmar penalty, drawdown, expected shortfall - with no live capital at risk. Kernel/agent_training_td3.c generates TD3 safety examples for policy distillation.

Gas accounting is static: kernel/testnet_gas_estimator.c returns a uint64_t bound per deployment. Kernel/lang_runtimes.c initializes the language runtime once at boot. Contracts cannot spawn threads, allocate unbounded memory, or access hardware directly. All I/O routes through the VFS and syscall layer in kernel/syscall.c.

The semantics are closed: no external oracles, no mainnet bridges, no key material in the kernel. Evolution steps in kernel/self_evolve.c mutate only paper strategies. This design targets verifiable, reproducible contract behavior for Web4 research on testnet only.
