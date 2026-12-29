# Cios Idea Per App Vm Isolation Qubes Mod

<!-- drafted by the CIOS dev queue (job #15384, model tier mid); merged on green CI, reported -->
## design

CIOS implements per-app VM isolation through a lightweight hypervisor layer integrated into the kernel. Each application runs in a dedicated guest VM with its own virtual CPU, memory space, and virtualized device interfaces. The host kernel manages VM lifecycle, scheduling, and resource quotas through the VMM subsystem in kernel/vmm.c and kernel/vma.c.

Memory isolation uses hardware page tables with extended page tables (EPT/NPT) on x86-64 and stage-2 translation on ARM64/RISC-V. The physical memory manager (kernel/pmm.c, kernel/pmm_portable.c) allocates disjoint frame ranges per VM. The slab allocator (kernel/slab.c) and heap (kernel/heap.c) operate within each VM's virtual address space, preventing cross-VM allocation leaks.

Device access follows the Qubes split-driver model. Front-end drivers in guest VMs communicate with back-end drivers in a privileged driver VM via virtio rings (kernel/virtio_blk.c, kernel/virtio_net.c, kernel/virtio_gpu.c). PCI passthrough uses the MSI/X allocator (kernel/msi.c) and IOMMU mappings for direct device assignment. Network isolation provides each VM a virtual NIC with independent MAC/IP stack (kernel/ipv4.c, kernel/tcp.c, kernel/udp.c).

Inter-VM communication uses a typed message bus over shared memory rings with capability-based endpoints. The scheduler (kernel/sched.c) enforces CPU time quotas per VM using hierarchical runqueues. VM exit/entry latency is minimized through paravirtualized syscalls (kernel/syscall.c) and batched I/O completions.

The design assumes a trusted driver VM for hardware access and a management VM for policy enforcement. All VM images are verified at boot via the update signature verifier (kernel/update_sig.c).
