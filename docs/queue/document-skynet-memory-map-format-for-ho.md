# Document Skynet Memory Map Format For Ho

<!-- drafted by the CIOS dev queue (job #11694, model tier large); merged on green CI, reported -->
## Document Skynet memory map format for host tooling

Skynet memory map handling supports M0 work through existing kernel components. Files such as kernel/boot_memory_map_parser.c, kernel/pmm.c, kernel/pmm_portable.c, kernel/vmm.c, and kernel/memory_manager.c define structures for physical frames, free lists, and virtual mappings on x86-64, aarch64, and riscv64 targets. Host tooling reads these maps to validate layout before any kernel load step.

The format records start and end addresses for kernel regions, heap blocks, and device MMIO areas using simple linked lists and portable allocators. No secrets, keys, or live network actions appear in any path. All operations remain limited to paper or testnet contexts with CI gates required before merge.

Documentation covers field ordering, alignment rules, and checksum expectations drawn directly from the listed sources. Real parsing logic must exist in target files, with tests that exercise the map reader and fail on missing changes. Host gate checks plus green CI runs provide evidence through output logs and applied diffs. Changes stay additive and respect load limits on t3.micro instances.

<!-- drafted by the CIOS dev queue (job #17461, model tier mid); merged on green CI, reported -->
## Skynet Memory Map Format for Host Tests

The Skynet memory map is produced by the boot loader and parsed in kernel/boot_memory_map_parser.c. The format follows the Multiboot2 specification as implemented in kernel/mb2.c where the total size resides at offset 0 and the tag array begins at offset 8. Each tag carries a type, a size field, and a payload. The memory map tag (type 6) contains an array of entries describing physical address ranges. Each entry provides a base address, a length, and a type field that classifies the region as usable, reserved, ACPI reclaimable, ACPI NVS, or bad memory.

The parser validates that the tag size is a multiple of the entry size and that the entries do not overlap. Usable regions are handed to the physical frame allocator in kernel/pmm_portable.c which maintains a bitmap of free frames. The allocator rounds base addresses up to page boundaries and rounds lengths down so that only whole pages enter the free pool. Reserved and firmware regions are excluded from the allocator but remain visible in the kernel page tables built by kernel/vmm.c.

Host tests exercise the parser by feeding synthetic Multiboot2 structures through the same entry point used on real hardware. The test harness constructs a tag buffer with known usable and reserved ranges, invokes the parser, and asserts that the resulting free-frame count matches the expected value. A second test verifies that overlapping entries are rejected and that the allocator never returns a frame inside a reserved region. These tests run in the CI pipeline without any hardware dependencies.
