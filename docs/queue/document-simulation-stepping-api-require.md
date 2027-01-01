# Document Simulation Stepping Api Require

<!-- drafted by the CIOS dev queue (job #7658, model tier mid); merged on green CI, reported -->
## Simulation Stepping API Requirements for CIOS Languages

The simulation stepping API provides deterministic, cycle-accurate execution control for CIOS language runtimes interacting with hardware models. It must expose a minimal surface: step, step_n, breakpoint_set, breakpoint_clear, register_read, register_write, memory_read, memory_write, and interrupt_inject. Each call returns a status code and advances the simulated machine by a defined number of cycles. The API is implemented in freestanding C11 within kernel/ and consumed by language runtimes via the syscall layer.

Hardware interfacing requires the API to model CPU state (general registers, control registers, FPU/SIMD), memory hierarchy (physical frames, page tables, cache lines), and device MMIO regions (virtio, NVMe, ENA, e1000e, xHCI). Device models must implement reset, config_read, config_write, queue_notify, and irq_raise callbacks. The stepping engine sequences these callbacks in program order without host-side scheduling nondeterminism.

Language runtimes (shell, agent, evolve, bytecode) invoke the API through syscall numbers allocated in syscall.c. The kernel validates pointers via uaccess.c, enforces quota via quota_state.c, and journals each step via syscall_journal.c. Tests in test_walkforward.c and evolve.c verify that stepping reproduces recorded instruction traces bit-for-bit.

Fallback chain for model execution: cios-model (primary), gemini, groq, openrouter, local. Each backend must produce identical stepping outputs for the same input trace. CI gate runs the trace comparison suite; any divergence fails the build. No mainnet, no live keys, paper/testnet only.
