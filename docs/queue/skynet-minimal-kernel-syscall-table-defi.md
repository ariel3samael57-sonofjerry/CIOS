# Skynet Minimal Kernel Syscall Table Defi

<!-- drafted by the CIOS dev queue (job #9361, model tier large); merged on green CI, reported -->
## Skynet: Minimal kernel syscall table definition doc

This paper-only interface spec defines the minimal kernel syscall table for CIOS version 0.99.0. The table lives inside kernel/syscall.c and provides dispatch for the freestanding C11 kernel across x86-64, aarch64, and riscv64. All operations stay confined to testnet and simulation runs. No mainnet activity, live orders, or real assets are involved. The definition process invokes cios-model with the ordered fallback chain gemini, then groq, then openrouter, then local. Real dispatch logic must exist in the target file. Tests are required to fail in the absence of the table entries. Host gate verification plus full CI must both pass green. Evidence consists of captured test output together with the applied unified diff. The spec references only existing sources such as syscall_journal.c and kernel.c. Changes remain additive. No secrets, keys, or wallet material appear. The document stays within the documented source tree limits.
