# Write Seal Vs Skynet Syscall Interface C

<!-- drafted by the CIOS dev queue (job #4953, model tier large); merged on green CI, reported -->
## SEAL vs Skynet syscall interface contract

This research document examines the syscall interface contract for language integration between SEAL and Skynet components in CIOS version 0.99.0. Kernel sources reside in the kernel directory as freestanding C11 code. The primary syscall implementation appears in kernel/syscall.c with 340 lines. Related kernel services include kernel/evolve.c at 590 lines and kernel/kernel.c at 286 lines. These files support core operations without reference to external networks or live execution.

The contract requires all language integrations to route through the documented syscall paths in syscall.c. SEAL paths emphasize additive changes only while Skynet paths focus on event handling and recovery mechanisms found in kernel/recover.c and kernel/panic_handler.c. Both must remain within paper or testnet boundaries. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Integration testing follows the established scheduler priorities for test_vectors and related milestones. Changes stay small and local. Documentation updates target docs/queue paths exclusively. Fallback model chains begin with cios-model then proceed through gemini, groq, openrouter, and local execution only when needed for validation. All procedures preserve the existing line counts and file structures listed in the source tree.
