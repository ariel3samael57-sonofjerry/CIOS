# Write Design Note On Vfs Stub For Skynet

<!-- drafted by the CIOS dev queue (job #16030, model tier mid); merged on green CI, reported -->
## Write design note on VFS stub for Skynet M3

The VFS module in kernel/vfs.c currently provides a foundational interface for file operations, but it lacks specific integration points required for the Skynet M3 milestone. This design note outlines the necessary changes to replace placeholder logic with functional code that supports the Skynet agent lifecycle. The primary objective is to ensure that file access requests from Skynet processes are routed correctly through the VFS layer, respecting permission boundaries and ensuring data integrity.

Current implementations rely on generic stubs that do not validate file paths or enforce access controls. The new design introduces a dedicated handler that maps Skynet-specific file descriptors to underlying block device operations. This ensures that read and write requests are processed atomically, preventing race conditions during concurrent access. The implementation must include robust error handling to detect invalid file states and report failures to the calling process without crashing the kernel.

To satisfy acceptance criteria, the patch must include real logic that modifies the VFS dispatch table to recognize Skynet file types. Tests must be added that verify successful file creation, reading, and deletion by a Skynet agent. These tests must fail if the VFS stub is reverted to its previous state, proving that the new logic is essential. The host gate will verify that the kernel boots correctly with the new VFS integration, and CI must remain green to ensure no regressions in existing file system operations.

The design prioritizes minimal changes to the existing VFS architecture, adhering to the no-waste principle. No new dependencies are introduced, and the code remains freestanding C11 compatible. This approach ensures that the Skynet M3 milestone is achieved without compromising kernel stability or performance. The final diff will show the exact modifications to the VFS dispatch logic and the addition of the Skynet-specific handler, providing clear evidence of the implementation.
