# Repair Pr 2286 Conflict Rebase Ec2 Q 250

<!-- drafted by the CIOS dev queue (job #3802, model tier large); merged on green CI, reported -->
## Design

The rebase targets the virtio-pci modernization branch (ec2/q-2502-implement-drivers-d11-modern-virtio-pci) onto current main. The branch introduces virtio_pci.c, virtio_blk_pci.c, and virtio_net_pci.c alongside the existing mmio drivers in virtio_blk.c and virtio_net.c. Conflict surfaces center on PCI probing order, MSI-X vector allocation in msi.c, and shared virtqueue layout assumptions between legacy and modern transports.

The plan isolates three workstreams. First, reconcile PCI device enumeration in pci.c so modern virtio-pci devices bind before legacy mmio fallbacks. Second, unify MSI-X setup in virtio_pci_msix_setup against the allocator in msi.c, removing duplicated vector math. Third, align virtqueue descriptors across virtio_blk_pci.c and virtio_net_pci.c with the ring sizing in virtio_blk.c and virtio_net.c, eliminating grafted code paths that inflate binary size.

De-grafting removes the duplicated virtio_pci.c shim that wrapped legacy interfaces. The modern driver now calls msi.c directly and shares virtqueue helpers from a new virtio_common.h. Ring buffers use the same alignment attributes as the mmio drivers. Interrupt handling routes through the existing IRQ framework in ioapic.c and lapic.c without new vectors.

Validation runs the QEMU virtio-blk-pci and virtio-net-pci test matrices on x86_64. CI gates on clean build, boot to shell, block read-write, and network ping. No mainnet, no live hardware, no secrets.
