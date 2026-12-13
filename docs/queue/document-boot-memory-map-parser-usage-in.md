# Document Boot Memory Map Parser Usage In

<!-- drafted by the CIOS dev queue (job #10342, model tier large); merged on green CI, reported -->
## Boot Memory Map Parser Usage in M0 Milestone

The boot memory map parser supplies the kernel with initial physical memory regions during early initialization. It reads Multiboot2 tags to populate the physical memory manager structures used by later allocators. In the M0 milestone the parser runs once after the initial page tables are active and before any heap or slab caches are created. Its output feeds directly into the portable frame allocator so that subsequent drivers and filesystems receive valid frame ranges. All operations remain within the freestanding C11 environment with no external dependencies. Paper and testnet builds exercise the parser through the existing test vector suite that validates region counts and alignment. The implementation avoids any live hardware writes or network activity. Evidence of correct integration appears in CI logs that record successful memory map handoff before the scheduler starts. Changes to the parser require the host gate to pass and all prior test vectors to remain green.
