# Write Design Note On Hardware Register A

<!-- drafted by the CIOS dev queue (job #2843, model tier large); merged on green CI, reported -->
## Hardware Register Access Primitives for Future Drivers

Hardware register access forms a core requirement for extending CIOS drivers beyond current implementations. Existing modules such as pci.c, ioapic.c, pit.c, and rtc.c already perform port-mapped and memory-mapped operations on x86_64 targets. A unified set of primitives would reduce duplication while preserving the freestanding C11 constraints used throughout kernel/.

The design centers on three portable functions that abstract byte, word, and double-word reads and writes. These functions accept an explicit address space tag to distinguish port I/O from MMIO regions. All accesses remain strictly ordered and avoid any implicit caching. Alignment checks occur at compile time where possible, with runtime guards limited to debug builds.

Future drivers for nvme.c, ena.c, and virtio variants can adopt the same interface without architecture-specific branches inside each module. The primitives integrate with the existing pmm and vmm layers to map device BARs safely. No live hardware interaction occurs; all validation stays within paper or testnet environments.

Milestone planning places this work under M6 to M10 tracks. Implementation begins with a minimal header that existing files can include without modification. Testing uses the single successful test_vectors path already recorded. The approach favors incremental addition over replacement, keeping total kernel size growth under control.
