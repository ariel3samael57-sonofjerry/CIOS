## CIOS Kernel Architecture Overview

CIOS version 0.99.0 is a freestanding C11 kernel organized in the kernel/ directory. Core subsystems include:

Memory and boot: boot_memory_map_parser.c parses firmware memory maps. audit26-1.c enforces a 6 GiB RAM budget. bcache.c implements a buffer cache for block I/O.

Block and storage: block.c exposes virtio-blk device access. ahci.c provides a placeholder AHCI SATA driver. nvme.c and nvme_admin.c implement NVMe support. loop.c handles loopback devices.

Filesystems: fat32.c and fat32_longname.c implement FAT32 with long filename support. tar.c reads tar archives. fs/ext2.c provides ext2 read support.

Networking: arp.c handles address resolution. net/udp.c and net/tcp.c implement transport protocols. net/ipv4.c routes packets. net/eth.c manages Ethernet frames. virtio_net.c drives virtio network interfaces.

Device drivers: virtio.c and virtio_ring.c implement the virtio transport. pci.c enumerates PCI devices. uart.c provides serial console. framebuffer.c and vga_text.c handle video output. ps2.c manages keyboard/mouse input.

Scheduling and sync: scheduler.c runs tasks. mutex.c and spinlock.c provide locking. atomic.h gives atomic operations. irq.c routes interrupts. apic.c and ioapic.c manage APIC hardware.

Userspace interface: syscall.c dispatches system calls. elf_loader.c loads ELF binaries. vdso.c maps a virtual DSO. bytecode_syscall.c runs bytecode tasks. agent.c and agent_training_td3.c host an embedded agent runtime.

Utilities: string.c, printf.c, panic.c, assert.c, log.c provide libc-like support. hexdump.c aids debugging. crc32.c computes checksums. entropy.c gathers randomness. kfuzz.c supports kernel fuzzing.

Power and platform: acpi.c parses ACPI tables and powers off. smbios.c reads SMBIOS structures. cpuid.c detects CPU features. msr.c accesses model-specific registers.

All code is freestanding C11 with no standard library dependencies. The kernel targets x86-64, aarch64, and riscv64.
