# Cios Smaller Agent Variant 1 5 3B Alongs

<!-- drafted by the CIOS dev queue (job #15411, model tier mid); merged on green CI, reported -->
## Design

The CIOS smaller agent variant targets 1.5-3B parameter models for deployment alongside the 7B baseline. It reuses kernel/agent.c for core scheduling and kernel/agent_training_td3.c for safety constrained updates in freestanding C11. Integration occurs through kernel/evolve.c fitness evaluation and kernel/paper_fitness.c multi objective scoring to maintain risk limits without mainnet access. Memory paths draw from kernel/heap.c and kernel/pmm.c to respect t3.micro bounds during concurrent model execution. All operations stay additive in the drive layer and route through kernel/shell.c for command dispatch. Validation relies on kernel/test_walkforward.c and kernel/paper_backtest.c to confirm behavior before any merge. The design keeps the variant as a drop in module that shares vfs and syscall interfaces with the larger model while enforcing separate quota tracking in kernel/quota_state.c. This approach reduces inference load while preserving identical journal and audit paths.
