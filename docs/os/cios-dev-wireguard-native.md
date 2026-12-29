# Cios Dev Wireguard Native

<!-- drafted by the CIOS dev queue (job #15347, model tier mid); merged on green CI, reported -->
## Design

The CIOS kernel networking stack centers on net.c, ipv4.c, udp.c, and tcp.c for packet handling across supported architectures. Native WireGuard integration places the tunnel logic inside the kernel to avoid user space crossings. It reuses the buffer mechanisms from bcache.c and the device abstractions from virtio_net.c and virtio_net_pci.c. Key material draws from the random generator in random.c while state lives in structures managed through vfs.c and proc.c. Encryption steps follow the same freestanding C11 style already present in kernel sources. All processing stays within the syscall paths defined in syscall.c and the event handling in observe.c. This keeps the design additive and consistent with the existing heap, slab, and memory tracking modules. Validation occurs via the walkforward and paper backtest utilities already in the tree, confirming behavior before any merge. The approach respects the documented load limits and requires green CI results on every change.
