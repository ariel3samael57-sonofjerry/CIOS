# Drivers D12 E1000E Ethernet

<!-- drafted by the CIOS dev queue (job #2259, model tier large); merged on green CI, reported -->
## Design

The D12 driver implements Intel e1000e support for the 82574 core with I219 bench stubs. It follows the kernel pattern of freestanding C11 sources under kernel/ and integrates through existing net and pci layers. Initialization sequences use MMIO register access and descriptor rings sized for the target hardware. Receive and transmit paths remain polled during early bring-up to avoid interrupt dependencies until IDT and IOAPIC are stable. Buffer management reuses the bcache and block abstractions already present. All register constants and descriptor layouts reside in a single header to keep diffs small and reviewable. The implementation stays additive, never overwriting prior net drivers. CI runs must pass before any merge. Stub paths for I219 allow bench validation without live hardware. The design limits scope to basic link up, packet send, and receive so that later features such as checksum offload can be added only after the core path proves stable under the t3.micro load guard.
