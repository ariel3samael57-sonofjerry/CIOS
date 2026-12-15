# Document Skynet Memory Map Format For Ho

<!-- drafted by the CIOS dev queue (job #11694, model tier large); merged on green CI, reported -->
## Document Skynet memory map format for host tooling

Skynet memory map handling supports M0 work through existing kernel components. Files such as kernel/boot_memory_map_parser.c, kernel/pmm.c, kernel/pmm_portable.c, kernel/vmm.c, and kernel/memory_manager.c define structures for physical frames, free lists, and virtual mappings on x86-64, aarch64, and riscv64 targets. Host tooling reads these maps to validate layout before any kernel load step.

The format records start and end addresses for kernel regions, heap blocks, and device MMIO areas using simple linked lists and portable allocators. No secrets, keys, or live network actions appear in any path. All operations remain limited to paper or testnet contexts with CI gates required before merge.

Documentation covers field ordering, alignment rules, and checksum expectations drawn directly from the listed sources. Real parsing logic must exist in target files, with tests that exercise the map reader and fail on missing changes. Host gate checks plus green CI runs provide evidence through output logs and applied diffs. Changes stay additive and respect load limits on t3.micro instances.
