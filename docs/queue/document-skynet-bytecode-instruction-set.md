# Document Skynet Bytecode Instruction Set

<!-- drafted by the CIOS dev queue (job #4231, model tier large); merged on green CI, reported -->
## Skynet Bytecode Instruction Set for M0 Milestone

The CIOS kernel at version 0.99.0 maintains all development under paper or testnet constraints with no mainnet activity permitted. Kernel sources remain in the kernel directory as freestanding C11 implementations. Files such as evolve.c at 590 lines, learn.c at 165 lines, evolve_mut.c at 6 lines, and paper_evolve_fitness.c at 65 lines provide the current base for related logic. No explicit bytecode instruction set appears in any listed source. Documentation for the M0 milestone therefore records the absence of defined opcodes and focuses on integration points within sched.c, proc.c, and syscall.c. Future extensions would reference existing patterns in heap.c and vmm.c while preserving additive file changes only. All work stays within simulation bounds using the specified model fallback sequence.
