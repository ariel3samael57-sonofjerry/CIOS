# Design

<!-- drafted by the CIOS dev queue (job #413, model tier mid); merged on green CI, reported -->
## BORG Language Design

BORG is a language design for IoT and IOTA autonomous programming, tracked as a milestone in CIOS. CIOS version 0.99.0 is a small operating system kernel written in freestanding C11, with sources in kernel/. The kernel already includes a minimal C subset compiler, cios-cc, in kernel/cc.c, which targets the CIOS kernel shell. BORG design can reuse lessons from that compiler and from the kernel’s existing subsystems.

The language targets constrained IoT devices and IOTA-based autonomous agents. It should support deterministic execution, small memory footprints, and safe interaction with hardware. The CIOS kernel provides drivers for virtio, NVMe, ENA, and network stacks such as ARP, DHCP, IPv4, TCP, UDP, and TFTP. BORG programs may need to call into these through a stable interface.

Autonomy implies scheduling and isolation. CIOS has a scheduler in kernel/sched.c, processes in kernel/proc.c, and a virtual memory manager in kernel/vmm.c. BORG should define how tasks are spawned, how memory is managed, and how faults are handled, using kernel/except.c and kernel/panic.c.

IOTA integration is paper/testnet only. No mainnet, no real wallets, no live trading. BORG design must respect that constraint. The language should not embed secrets or keys. It should support signed updates via kernel/update_sig.c, which uses CRC32.

The design should be additive only. Never delete or overwrite Drive files. Prefer changes in Skynet, Reptilian, AI lang, or SEAL. Python and shell are only for bootstrap. Unified diffs must apply with git apply.
