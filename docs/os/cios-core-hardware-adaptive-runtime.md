# Cios Core Hardware Adaptive Runtime

<!-- drafted by the CIOS dev queue (job #16278, model tier mid); merged on green CI, reported -->
## Design

CIOS version 0.99.0 implements a hardware-adaptive runtime in its freestanding C11 kernel sources under kernel/. The design centers on portable abstractions that detect and configure CPU features across x86-64, aarch64, and riscv64 targets. Files such as cpu.c handle CPU identification via CPUID on amd64 while lapic.c and ioapic.c manage local and I/O APIC initialization for interrupt routing. Similar portable paths appear in pmm_portable.c for physical memory allocation and shell_port.c for shell operation on all arches through arch_hal, vfs, and process layers.

The runtime selects drivers at build time and runtime based on detected hardware. virtio_blk.c and virtio_net.c provide mmio paths for aarch64 and riscv64, while virtio_blk_pci.c and virtio_net_pci.c cover x86_64 PCI variants. nvme.c supplies a polled PCIe block driver, and ena.c supports Amazon ENA adapters on EC2 Nitro instances. usb.c, xhci.c, and ps2.c cover storage and input across supported platforms. Memory management in heap.c, slab.c, and vmm.c remains architecture neutral after early boot setup in fb.c.

This approach keeps core logic shared while confining architecture specifics to thin HAL layers. The result supports consistent kernel services without per-platform forks in higher-level components such as sched.c, syscall.c, and vfs.c.
