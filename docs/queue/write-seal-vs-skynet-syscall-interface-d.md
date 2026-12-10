# Write Seal Vs Skynet Syscall Interface D

<!-- drafted by the CIOS dev queue (job #6355, model tier large); merged on green CI, reported -->
## Write SEAL vs Skynet syscall interface design note

This design note covers syscall interface distinctions between SEAL and Skynet paths in CIOS version 0.99.0. Kernel sources reside in kernel/. The syscall implementation appears in kernel/syscall.c at 340 lines. Skynet references occur in kernel/panic_handler.c as the Skynet Kernel Panic Handler and in kernel/sys_timer.c as the Skynet hardware timer syscall stub. These components operate under freestanding C11 constraints for x86-64, aarch64, and riscv64 targets.

SEAL changes receive preference per established practice for kernel modifications. Integration research remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders apply. The interface must support real logic in target files with accompanying tests that fail absent the update. Host gate verification and green CI status form acceptance requirements. Evidence consists of test output paired with the applied diff.

Existing files such as kernel/evolve.c at 596 lines and kernel/claim.c at 8 lines provide related job and fitness handling. Documentation stays additive. Word count and format constraints ensure the note remains concise and directly usable for further review.
