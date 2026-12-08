# Cios Language Feature Expansion Gap Surv

<!-- drafted by the CIOS dev queue (job #4998, model tier large); merged on green CI, reported -->
## CIOS language feature expansion: gap survey + first expansion batch with diagnostics

The CIOS kernel relies on a minimal C subset compiler for its shell and driver modules. Gap survey of the 479-line compiler implementation shows incomplete coverage of struct bitfields, certain initializer forms, and extended diagnostics for freestanding C11 code. These gaps affect 22 source files that interact with the compiler during builds for x86-64, aarch64, and riscv64 targets.

First expansion batch adds bitfield support and line-aware error reporting. Changes remain additive and preserve compatibility with existing heap allocation, virtual memory management, and process scheduling. Diagnostics integrate with the console subsystem to output token positions without altering core exception handling.

Survey results prioritize expansions that improve driver compilation success rates while respecting load constraints on target hardware. All updates undergo test vector validation before merge. This batch establishes a baseline for further language growth tied directly to observed kernel module requirements.
