# Document Skynet Kernel Boot Sequence For

<!-- drafted by the CIOS dev queue (job #1695, model tier large); merged on green CI, reported -->
## Skynet Kernel Boot Sequence for M0 Milestone Report

The M0 milestone report examines the initial kernel boot path in CIOS version 0.99.0. Execution begins with Multiboot2 information parsed in kernel/mb2.c. The boot memory map is processed through kernel/boot_memory_map_parser.c to establish early physical regions. Kernel startup continues in kernel/kernel.c, which initializes the physical memory manager from kernel/pmm.c and the portable allocator in kernel/pmm_portable.c. Frame tables and kernel boundaries are set using symbols from kernel/pmm.c. Console output is prepared via kernel/console.c at the fixed VGA address. Interrupt structures are configured in kernel/idt.c and kernel/gdt.c. Early device and filesystem layers follow from kernel/block.c and kernel/vfs.c. The sequence records no live execution or external dependencies. All steps remain within freestanding C11 sources under the kernel/ directory. The report confirms additive documentation only and limits scope to test or paper environments.
