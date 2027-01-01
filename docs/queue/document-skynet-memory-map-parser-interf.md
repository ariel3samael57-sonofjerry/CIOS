# Document Skynet Memory Map Parser Interf

<!-- drafted by the CIOS dev queue (job #17496, model tier tiny); merged on green CI, reported -->
## Skynet Memory Map Parser Interface Contract

The Skynet memory map parser defines a strict interface for interpreting boot-time memory descriptors. The primary entry point accepts a pointer to the raw descriptor table and its length in bytes. It returns a structured array of memory regions, each containing a physical start address, size, and type flag. The parser validates alignment and ensures no overlapping regions exist. If validation fails, it returns a negative error code and leaves the output buffer untouched.

The interface guarantees that all addresses are 4K aligned. The type flag distinguishes between usable RAM, reserved firmware areas, and ACPI data. Callers must not modify the input descriptor table during parsing. The parser is stateless and thread-safe, allowing concurrent use in multi-core initialization. Memory for the output array is allocated by the caller, who must provide sufficient space for the maximum expected region count.

This contract supports the CIOS kernel's early boot phase, where accurate memory mapping is critical for allocator initialization. The parser rejects malformed inputs immediately, preventing silent corruption. It does not perform any I/O operations, relying solely on the provided buffer. Error codes are standardized across the kernel, ensuring consistent handling in higher-level subsystems.

The design prioritizes safety and determinism. No dynamic allocation occurs within the parser itself, avoiding heap fragmentation during early boot. The interface is stable, with no planned breaking changes in version 0.99.0. Documentation must reflect these constraints clearly, ensuring developers understand the preconditions and postconditions. This clarity reduces integration errors and supports reliable kernel initialization across diverse hardware configurations.
