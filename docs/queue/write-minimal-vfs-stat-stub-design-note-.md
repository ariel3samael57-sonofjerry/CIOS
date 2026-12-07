# Write Minimal Vfs Stat Stub Design Note 

<!-- drafted by the CIOS dev queue (job #3228, model tier large); merged on green CI, reported -->
## Minimal VFS stat stub design note for M3

This note outlines a minimal stat stub addition to the VFS layer for milestone M3. The goal is a single entry point that returns basic file metadata without full inode traversal or device-specific logic. Implementation stays within existing kernel/vfs.c structures and reuses the current file descriptor table.

The stub accepts a path and a stat buffer pointer. It performs a lookup via the registered filesystem operations, copies size, mode, and timestamps if available, and returns zero on success or a negative error code. No new allocations or locks beyond the existing VFS mutex are introduced.

Fallback behavior returns a fixed zeroed buffer for unsupported filesystems to keep shell commands functional. All changes remain in freestanding C11 and target the documented arches only. The design avoids any external dependencies or runtime configuration files.

Testing is limited to paper backtest vectors and unit checks inside the kernel shell. The stub serves as a foundation for later M4 extensions while keeping total added lines under thirty. This approach satisfies the requirement for additive, reviewable documentation that compiles cleanly on the reference build.
