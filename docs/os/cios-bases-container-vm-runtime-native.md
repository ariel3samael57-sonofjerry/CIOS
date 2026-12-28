# Cios Bases Container Vm Runtime Native

<!-- drafted by the CIOS dev queue (job #15376, model tier mid); merged on green CI, reported -->
## Design

CIOS implements a native container and VM runtime to isolate workloads without external hypervisor dependencies. The architecture separates kernel-level resource management from user-space orchestration. The VFS layer provides a unified namespace for file access, allowing containers to share the host filesystem or mount isolated volumes. Process isolation relies on the existing scheduler and memory manager, which enforce strict boundaries between container instances. Each container receives a dedicated virtual address space, preventing cross-container memory access.

Network isolation uses the built-in TCP/IP stack. Containers can be assigned virtual network interfaces, routed through the host network, or placed in isolated bridge networks. The kernel handles packet filtering and NAT transparently. Storage isolation is managed through the block device layer. Containers can access raw block devices or filesystems mounted by the host. The runtime ensures that storage operations respect the container's resource limits.

Resource control is integrated into the scheduler. CPU time is allocated based on priority and weight. Memory usage is capped per container, with the kernel enforcing limits via page table manipulation. I/O bandwidth is throttled at the block and network driver levels. This prevents any single container from starving others of resources.

The runtime API is minimal and synchronous. System calls are intercepted and translated into kernel operations. Security is enforced by the kernel's access control lists. Each container runs with a restricted set of capabilities. The design prioritizes simplicity and security over feature completeness. No external daemons are required. The runtime is part of the kernel image, reducing attack surface and startup time. This approach ensures that containers run with the same performance characteristics as native processes.
