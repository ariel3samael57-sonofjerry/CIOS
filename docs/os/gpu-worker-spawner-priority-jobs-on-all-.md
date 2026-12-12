# Gpu Worker Spawner Priority Jobs On All 

<!-- drafted by the CIOS dev queue (job #10638, model tier large); merged on green CI, reported -->
## GPU Worker Spawner Design

The GPU worker spawner assigns priority jobs to all open GPUs via balancer integration. It scans available devices at startup and routes tasks according to explicit priority values stored in job descriptors. Higher priority entries preempt lower ones on the same GPU while the balancer redistributes excess load to idle units. This prevents starvation and keeps utilization balanced across the set of active adapters. The design builds directly on the desktop interface module and the virtual GPU driver already present in the kernel tree. No new device files or external dependencies are introduced. Job dispatch remains inside the freestanding C11 environment and respects existing memory and scheduling constraints. Verification requires test cases that fail when priority ordering or multi-GPU routing is removed. The resulting behavior improves throughput for mixed graphical and compute workloads without altering core kernel entry points or panic paths.
