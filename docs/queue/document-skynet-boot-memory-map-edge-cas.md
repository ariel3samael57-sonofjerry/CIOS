# Document Skynet Boot Memory Map Edge Cas

<!-- drafted by the CIOS dev queue (job #8139, model tier large); merged on green CI, reported -->
## Document Skynet boot memory map edge cases

Skynet boot memory map handling in CIOS version 0.99.0 centers on the parser in kernel/boot_memory_map_parser.c and the Multiboot2 structures in kernel/mb2.c. The parser reads size at offset zero and tags beginning at offset eight. Edge cases include zero-length maps, misaligned tags, and missing memory map tags on x86-64, aarch64, and riscv64 targets.

The implementation must validate tag types before accessing memory descriptors. It records only available and reserved regions while skipping ACPI reclaimable and NVS entries during early initialization. Portable frame allocation in kernel/pmm_portable.c and kernel/pmm.c depends on these parsed ranges to avoid overlap with kernel image bounds marked by _kernel_start and _kernel_end.

Paper-only testing uses synthetic Multiboot2 blobs to exercise boundary conditions such as oversized tags and truncated maps. Failures surface when the parser returns without populating the free list or when it accepts invalid type fields. Host gate verification and CI runs confirm that changes produce passing test output before any merge. The document records observed failure modes and the exact conditions that trigger them during freestanding C11 execution.
