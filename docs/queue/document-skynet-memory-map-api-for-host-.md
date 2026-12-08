# Document Skynet Memory Map Api For Host 

<!-- drafted by the CIOS dev queue (job #3533, model tier large); merged on green CI, reported -->
## Document Skynet memory map API for host unit testing

CIOS version 0.99.0 provides kernel sources under the kernel directory for freestanding C11 operation. The boot memory map parser resides in kernel/boot_memory_map_parser.c at 28 lines and builds directly on Multiboot2 structures defined in kernel/mb2.c at 65 lines, where size occupies offset zero and tags begin at offset eight. Physical frame allocation appears in kernel/pmm.c at 150 lines, exposing _kernel_start and _kernel_end symbols, while kernel/pmm_portable.c supplies a portable allocator at the same length. Supporting structures include the simple linked list in kernel/memory_manager.c at 40 lines and the tracking typedef in kernel/memory_tracking.c at 37 lines.

The Skynet memory map API exposes these components for host unit testing. It closes the gap left by prior boot parser work by allowing offline verification of memory regions, frame availability, and multiboot tags without target hardware. The design remains additive, respects existing file boundaries, and supports only paper or testnet scenarios. Documentation of the API therefore centers on the documented entry points from the listed files so that unit tests can exercise map parsing, region classification, and allocator initialization in isolation.
