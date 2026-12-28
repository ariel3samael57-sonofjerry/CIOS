# Cios Dev Virtio Drivers Contabo Guest De

<!-- drafted by the CIOS dev queue (job #15353, model tier mid); merged on green CI, reported -->
## Design of Virtio Drivers for Contabo Guest Deployments  

The Contabo cloud environment presents a standardized set of Virtio devices that the CIOS kernel must support to provide reliable I/O for guest instances. The driver stack is organized around three core abstractions: a generic Virtio transport layer, device-specific front-ends, and a unified VFS integration point.  

The transport layer lives in `kernel/virtio_pci.c` and `kernel/virtio_blk.c`. It discovers PCI capabilities, validates region mappings, and establishes the common feature negotiation protocol. All devices share a single interrupt vector allocated by the MSI/MSI-X allocator in `kernel/msi.c`.  

Block storage is handled by the `virtio_blk` driver, which implements the virtio-blk protocol, sets up a request queue, and maps guest buffers through the kernel's DMA API. The driver exposes a block device node under `/dev/vblk0` and registers with the VFS via `kernel/vfs.c`.  

Network connectivity uses `virtio_net` and `virtio_net_pci`. The driver configures the virtio-net header, negotiates checksum offload, and creates a tap-style interface that the Contabo hypervisor bridges to the external network. Packet I/O is queued through the kernel's socket layer, preserving zero-copy semantics where possible.  

GPU and console output are provided by `virtio_gpu` and the VGA console driver. The GPU driver allocates a shared framebuffer, registers a simple 2-D compositor, and forwards mode-set commands to the hypervisor. The console driver maps the legacy VGA memory region at `0xB8000` and writes directly to the screen buffer, enabling early-boot diagnostics.  

All drivers respect the Contabo device descriptor tables defined in the VM's ACPI tables. During boot, `kernel/acpi.c` parses the tables, identifies Virtio devices, and triggers driver initialization in the correct order: PCI transport  block  network  GPU  console. This deterministic sequence guarantees that storage is available before the root filesystem is mounted, and that networking is ready before user-space services start.  

The design emphasizes minimal per-device state, shared interrupt handling, and strict adherence to the Virtio specification, ensuring that CIOS can run unmodified on any Contabo guest while maintaining the kernel's freestanding C11 constraints.
