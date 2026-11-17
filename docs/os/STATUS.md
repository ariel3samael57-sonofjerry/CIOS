# Status

<!-- drafted by the CIOS dev queue (job #6, model tier mid); needs human review -->
## Kernel subsystem status page

The memory subsystem comprises a simple free-list kernel heap and physical memory managers. The physical memory manager uses kernel start and end symbols to manage frames, while a portable allocator supports M1 requirements. Frame buffer initialization relies on boot page tables defined in assembly.

The scheduler manages process execution, supported by CPU identification routines for x86-64 and amd64 architectures. Interrupt handling is established through the Global Descriptor Table and Interrupt Descriptor Table, with a dedicated exception handler managing vector-based errors.

System calls are implemented in a dedicated module that interfaces with the process manager. The VFS layer provides a unified file interface, backed by the AIFS image file system. This file system supports journaling for data integrity and integrates with block device drivers.

Network capabilities include IPv4, TCP, UDP, and DHCP protocols. The stack supports multiple hardware interfaces, including Amazon ENA for EC2 Nitro instances, virtio-mmio, and virtio-pci drivers for both block and network devices. An ARP module handles address resolution, while a TFTP client supports network booting.

Drivers cover storage and input. Block devices are supported via NVMe, virtio-blk, and generic block interfaces. Input is handled by PS/2 keyboard and mouse drivers for x86 and QEMU environments. A minimal C compiler, cios-cc, is included for the kernel shell.

The GUI subsystem implements a desktop environment with display management and accessibility features. Update signing uses CRC32-IEEE checksums to verify integrity. The shell provides a comprehensive command-line interface, with a portable version supporting all architectures via HAL and VFS abstractions.
