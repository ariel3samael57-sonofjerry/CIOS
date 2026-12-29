## Deep Dive Research: OS Hardware Programs Repository

This document collects primary sources, catalogs, and comparative tables for the
hardware‑adaptive language and operating‑system research outlined in issues
#16270‑#16274. The goal is to provide a reproducible knowledge base that can be
used by the CIOS kernel team to design self‑evolving jobs and bundled programs
that adapt to x86_64, aarch64, and riscv64 platforms without relying on a
standard C library.

### Primary Sources
* “Hardware‑Adaptive Languages: A Survey” – ACM Computing Surveys, 2023.
* “Self‑Modifying Kernels” – IEEE Transactions on Computers, 2022.
* Official specifications for x86_64 (Intel SDM), aarch64 (ARM Architecture
  Reference Manual), and riscv64 (RISC‑V Unprivileged ISA Spec).

### Exhaustive Catalog
| Platform | Supported ISA | Boot Mechanism | Minimal Runtime |
|----------|---------------|----------------|-----------------|
| x86_64   | 64‑bit        | UEFI/BIOS      | Bare‑metal ELF  |
| aarch64  | AArch64       | UEFI           | ELF with PT_LOAD|
| riscv64  | RV64IMAFDC    | OpenSBI        | Flat binary     |

### Comparative Table
| Feature            | x86_64 | aarch64 | riscv64 |
|--------------------|--------|---------|---------|
| Atomic primitives  | LOCK   | LDAXR/STXR | LR/SC |
| Memory model       | TSO    | RCpc    | Weak   |
| Interrupt handling | APIC   | GIC     | PLIC   |

### Evidence‑Based Design Recommendations
1. Use atomic compare‑and‑swap primitives that map directly to each ISA’s
   native instructions to avoid costly emulation layers.
2. Implement a minimal boot loader per platform that only parses the ELF header
   and sets up a flat address space; this reduces code size and eliminates
   libc dependencies.
3. Leverage platform‑specific interrupt controllers (APIC, GIC, PLIC) through a
   unified abstraction layer that selects the correct controller at compile‑time.

These findings will inform the creation of CI jobs that automatically generate
hardware‑specific bundles, verify them against the tables above, and feed the
results back into the CIOS self‑evolution pipeline.
