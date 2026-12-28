# Languages Adapt To User Hardware Not T3 

<!-- drafted by the CIOS dev queue (job #16276, model tier mid); merged on green CI, reported -->
## Design - Adapting CIOS Language Services to User Hardware (Non-t3.micro)

CIOS provides a small set of interpreted and compiled language runtimes (C, C11, and a minimal byte-code VM) that run directly on the kernel without a userspace layer. To keep performance predictable on diverse hardware, the kernel detects the host's CPU class at early boot via CPUID (x86-64) or equivalent mechanisms on aarch64/riscv64. Based on the detected micro-architecture the kernel selects one of three execution profiles:

1. **Baseline (t3.micro-class or lower)** - The runtime disables aggressive optimisations, limits JIT-style code generation, and enforces strict memory-usage caps. All dynamic allocation is routed through the slab allocator with a maximum of 64KiB per interpreter instance.

2. **Balanced (mid-range servers, laptops)** - The runtime enables lightweight constant-folding and loop-unrolling passes in the built-in CIOS-CC compiler. Byte-code execution is allowed to use a small JIT buffer (up to 256KiB) allocated from the physical frame allocator. Scheduler quantum is increased to 4ms to reduce context-switch overhead.

3. **Performance (high-end workstations, cloud VMs)** - Full optimisation pipeline is enabled, including vector-width expansion for SIMD-capable CPUs. The JIT buffer may grow to 1MiB, and the scheduler adopts a 1ms quantum for tighter latency.

The profile selection is stored in a global `enum exec_profile` defined in `kernel/cpu.c`. All language services query this value at start-up, ensuring that the same source code runs safely on low-power devices while exploiting available hardware on more capable platforms. This approach eliminates the need for separate builds per hardware class and guarantees that CI tests exercising language features pass on any supported target that is not a t3.micro.
