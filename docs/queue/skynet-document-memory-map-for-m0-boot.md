# Skynet Document Memory Map For M0 Boot

<!-- drafted by the CIOS dev queue (job #6512, model tier large); merged on green CI, reported -->
## Skynet: Document memory map for M0 boot

CIOS version 0.99.0 places the kernel in the lower 1 MiB during M0 boot. The multiboot2 header at offset zero supplies the initial memory map via the boot_memory_map_parser. Kernel symbols mark the loaded image between _kernel_start and _kernel_end in pmm.c. The VGA text buffer occupies physical address 0xB8000 and remains identity-mapped for early console output. Page tables begin construction in fb.c to transition from 16-bit real mode into 64-bit long mode. Physical frames below 1 MiB stay reserved for BIOS data areas and the initial stack. The heap allocator in heap.c draws from the first free range reported after the kernel image. All addresses remain below 4 GiB on the supported x86-64, aarch64, and riscv64 targets. No device memory or ACPI tables are claimed until acpi.c runs after the first scheduler tick. This layout supports the minimal freestanding C11 environment required for later milestones while keeping the boot path free of external dependencies.
