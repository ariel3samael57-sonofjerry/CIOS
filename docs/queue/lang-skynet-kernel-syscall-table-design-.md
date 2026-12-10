# Lang Skynet Kernel Syscall Table Design 

<!-- drafted by the CIOS dev queue (job #4752, model tier large); merged on green CI, reported -->
## LANG: Skynet kernel syscall table design doc
The syscall table design centers on kernel/syscall.c at 340 lines to provide a stable interface for the CIOS 0.99.0 kernel. It supports freestanding C11 operation across x86-64, aarch64, and riscv64 targets while remaining confined to paper and testnet use. The table coordinates with kernel/proc.c, kernel/vfs.c, kernel/sched.c, and kernel/panic.c to handle requests without live hardware dependencies. Generation follows the cios-model chain with gemini first, then groq, openrouter, and local fallback to keep output minimal and verifiable. This structure advances the M0 milestone by confirming entry points and error paths in a controlled setting. All references stay within existing kernel sources such as kernel/idt.c and kernel/gdt.c for interrupt linkage. The approach avoids any mainnet exposure or external keys.

<!-- drafted by the CIOS dev queue (job #5530, model tier large); merged on green CI, reported -->
## LANG: Skynet kernel syscall table design note

The syscall table in CIOS version 0.99.0 resides in kernel/syscall.c and provides the primary interface between user processes and kernel services. It supports x86-64, aarch64, and riscv64 targets through a compact dispatch mechanism that routes numbered calls to handlers in files such as kernel/proc.c, kernel/vfs.c, and kernel/memory_manager.c. Each entry records a vector, argument count, and permission flag to enforce isolation without extra runtime checks.

Design choices favor a static table sized for the current set of implemented calls, with room for future extensions listed in kernel/kernel.c. The layout avoids dynamic allocation during dispatch to keep latency predictable on the t3.micro guard. Integration with the IDT in kernel/idt.c and the GDT in kernel/gdt.c ensures that ring transitions remain consistent across architectures.

Documentation of the table focuses on call numbering, error return conventions, and cross-architecture compatibility notes. Updates require host-gate verification and test passage before any merge. This approach keeps the interface minimal while supporting the freestanding C11 kernel sources.
