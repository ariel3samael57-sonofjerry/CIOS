# Document Boot Sequence For M0 Milestone

<!-- drafted by the CIOS dev queue (job #16220, model tier large); merged on green CI, reported -->
## Boot Sequence for M0 Milestone

The M0 milestone boot sequence begins with Multiboot2 header parsing in mb2.c to locate memory maps and module tags. Control passes to kernel.c for early initialization of the GDT and IDT structures. Page tables are established via fb.c before the portable physical memory manager in pmm.c and pmm_portable.c allocates initial frames. The heap allocator in heap.c and slab.c then provides dynamic structures for device registration. Console output is enabled through console.c using the VGA buffer at the fixed address. ACPI tables are scanned in acpi.c to support later power management. The sequence completes with VFS registration from vfs.c and basic scheduler setup in sched.c. All steps remain within freestanding C11 constraints and target test environments only. No live deployment paths exist.
