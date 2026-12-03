# Document Numerics Rigor Requirements For

<!-- drafted by the CIOS dev queue (job #1567, model tier mid); merged on green CI, reported -->
## Numerics Rigor Requirements for CIOS Engineering Research Kit

CIOS operates in a freestanding C11 environment without standard library math support. All numeric computation must be deterministic, overflow-safe, and architecture-independent across x86-64, aarch64, and riscv64 targets.

Integer arithmetic in the kernel uses explicit width types (uint32_t, uint64_t, size_t) with checked operations for allocation sizes, page-frame counts, and network packet lengths. The physical memory manager (pmm.c, pmm_portable.c) validates frame arithmetic against kernel bounds (_kernel_start, _kernel_end) before committing mappings. Virtual memory calculations in vmm.c use shift-based page-index math with explicit masking to prevent sign-extension errors on 64-bit pointers.

Network stack checksums (tcp.c, udp.c, ipv4.c, update_sig.c) implement RFC-compliant ones-complement addition with carry folding using 32-bit accumulators. The CRC32-IEEE routine in update_sig.c uses a precomputed table with byte-wise processing to avoid data-dependent timing variation.

Block device drivers (virtio_blk.c, virtio_blk_pci.c, nvme.c, block.c) convert between 512-byte logical sectors and 4 KiB physical pages using division and multiplication checked against device capacity limits. The NVMe driver validates LBA ranges against namespace size before issuing commands.

Scheduler time accounting (sched.c, lapic.c, pit.c) uses 64-bit tick counters with explicit frequency scaling to nanoseconds. Random number generation (random.c) combines RDRAND with a software LFSR fallback, both producing full-width 64-bit entropy.

All numeric constants use ULL or U suffixes. No floating-point operations exist in the kernel image. Compilation flags enforce -fno-builtin -ffreestanding -Woverflow -Wshift-count-overflow across all architectures.
