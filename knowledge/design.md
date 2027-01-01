## Design

CIOS is a freestanding C11 kernel for x86-64, aarch64, and riscv64. The architecture separates architecture-specific code (entry points, page-table setup, CPUID, lapic, ioapic, MSI) from portable subsystems. Physical memory is managed by a frame allocator (pmm_portable.c) with a portable fallback; virtual memory uses a recursive page-table map (vmm.c) and per-process VMA lists (vma.c). The heap builds on a simple free-list (heap.c) and a slab cache (slab.c) for fixed-size objects.

Processes are created through ELF loading (elf.c) into user address spaces with copy-on-write fork semantics. The scheduler (sched.c) runs a run-queue with priority bands; context switch uses per-thread TSS RSP0 (port_2327.c). System calls enter through a vectored IDT (idt.c, syscall.c) with uaccess.c validating user pointers.

The VFS (vfs.c) provides a unified namespace mounting ramfs, ext2, FAT, and the native AIFS image filesystem (diskfs.c). Block devices register through a common block layer (block.c) backed by virtio-blk (MMIO and PCI), NVMe, AHCI, and IDE drivers. Network stack layers ARP, IPv4/IPv6, TCP, UDP, and sockets (socket.c) over virtio-net, e1000e, and ENA NICs. DHCP and DNS clients configure interfaces at boot.

Graphics initialize via multiboot2 framebuffer tags (mb2.c, fb.c) with an 8x8 font (fb_hal.c) and a compositing desktop (gui.c). Input uses PS/2 and USB HID. A minimal shell (shell.c, shell_port.c) includes a C subset compiler (cc.c) for on-target scripting. Logging, journaling, and panic handling (journal.c, panic_handler.c) persist across reboots. All trading and risk modules are paper-only stubs compiled conditionally.
