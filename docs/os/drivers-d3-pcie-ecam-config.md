# Drivers D3 Pcie Ecam Config

<!-- drafted by the CIOS dev queue (job #2251, model tier mid); merged on green CI, reported -->
## Design

The PCI subsystem in CIOS is designed to provide a unified interface for accessing and configuring PCI devices across different architectures. It leverages the Extended Configuration Access Mechanism (ECAM) to simplify configuration space access. The design includes functions for reading and writing configuration registers at various bit-widths (8, 16, 32 bits). Additionally, it supports enabling bus mastering and retrieving Base Address Registers (BARs) to facilitate device initialization and communication.

The implementation is optimized for x86_64 architecture using inline assembly for direct hardware interaction. For non-x86 platforms, placeholder functions are provided to ensure compatibility without actual functionality. This design ensures flexibility and ease of integration while maintaining performance and reliability.
