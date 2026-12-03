# Osint Propulsion Heritage Engineering No

<!-- drafted by the CIOS dev queue (job #1368, model tier large); merged on green CI, reported -->
## Design

The propulsion heritage engineering track maps legacy RMD Bullpup and XLR99 control logic onto the CIOS space track. This design prioritizes deterministic, low-latency execution within the existing kernel architecture. The system leverages the freestanding C11 environment to ensure minimal overhead for real-time trajectory calculations.

Core state management utilizes the slab allocator for predictable memory access patterns. This prevents fragmentation issues that could introduce jitter during critical propulsion phases. The eventfd mechanism provides multi-subscriber notifications for state transitions, allowing independent modules to react to thrust adjustments without polling.

Network telemetry is handled through the existing UDP and TCP stacks. Packet loss is mitigated by the journal module, which logs critical state changes to persistent storage. This ensures that even if a transmission fails, the local record remains intact for post-flight analysis. The design explicitly avoids complex floating-point operations in favor of fixed-point arithmetic where possible, aligning with the kernel's performance constraints.

Safety mechanisms are embedded directly into the syscall layer. Any command that exceeds predefined thrust or duration limits is rejected before execution. This fail-safe approach ensures that software bugs cannot result in physical damage to the propulsion system. The GUI module provides a minimal interface for monitoring these safety states, displaying only essential metrics to reduce cognitive load on operators.

Integration with the VFS allows configuration files to be loaded from standard block devices. This supports both NVMe and virtio-blk backends, ensuring compatibility across different hardware platforms. The design remains strictly additive, avoiding modifications to existing kernel structures. All new code is isolated in dedicated modules to simplify testing and maintenance. This modular approach facilitates independent verification of each component before full system integration.
