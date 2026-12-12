# Document Skynet Memory Map Layout For Ho

<!-- drafted by the CIOS dev queue (job #5228, model tier large); merged on green CI, reported -->
## Document Skynet memory map layout for host testing

Skynet memory layout for host testing follows the physical and virtual structures defined in the kernel sources. The physical frame allocator in pmm.c and pmm_portable.c manages frames starting after the kernel image bounded by _kernel_start and _kernel_end symbols. The memory manager in memory_manager.c and memory_tracking.c maintains a linked list of free blocks for allocation tracking during test runs.

Virtual memory handling in vmm.c and vma.c establishes page tables loaded from fb.c during boot. The heap in heap.c provides a free-list allocator above the initial mapped region. Console and device mappings reserve fixed addresses such as the VGA buffer at 0xB8000 in console.c. Multiboot2 information parsed in mb2.c supplies the initial memory map tags for host verification.

All layout decisions remain paper-only and apply exclusively to testnet or simulated environments. No live deployment occurs. The layout supports host gate checks by exposing observable regions for queue_monitor and supply_verify routines. Changes require green CI before any merge. This description stays within the documented kernel files and avoids external assumptions.
