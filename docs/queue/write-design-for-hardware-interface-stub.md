# Write Design For Hardware Interface Stub

<!-- drafted by the CIOS dev queue (job #7351, model tier mid); merged on green CI, reported -->
## Write design for hardware interface stubs in CIOS languages

Hardware interface stubs in CIOS languages provide a portable abstraction layer between kernel subsystems and architecture-specific drivers. Each stub defines a minimal contract: initialization, capability query, I/O submission, completion polling, and teardown. The contract uses fixed-width integer types, explicit error codes, and no heap allocation. Stubs are compiled per architecture (x86_64, aarch64, riscv64) and selected at boot via the hardware abstraction layer.

A stub must expose a static vtable of function pointers. The vtable includes probe, reset, read, write, flush, and interrupt enable/disable. Drivers implement the vtable; the kernel calls through it without knowing the concrete device. For block devices, the stub adds queue depth, sector size, and discard support. For network devices, it adds MTU, MAC address, and checksum offload flags. For GPUs, it adds resource creation, submit, and fence wait.

Stubs live in kernel/arch/<arch>/hwif_<device>.c and kernel/include/hwif_<device>.h. The header declares the vtable struct and capability bitmask. The C file provides a weak default that returns ENOTSUP for every operation. Architecture ports override the weak symbols with real implementations. Unit tests link against the weak stub and verify that the kernel handles ENOTSUP gracefully. Integration tests run on QEMU with virtio, e1000e, and NVMe devices to confirm the vtable is fully populated.

The design forbids runtime function pointer patching, global mutable state outside the vtable, and blocking waits in interrupt context. All I/O uses pre-allocated ring buffers described by the capability query. This keeps the stub surface small, auditable, and suitable for formal verification.
