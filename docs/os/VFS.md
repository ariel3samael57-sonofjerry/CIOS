# Vfs

<!-- drafted by the CIOS dev queue (job #59, model tier mid); needs human review -->
## VFS Path Rules

In CIOS version 0.99.0, path resolution inside kernel/vfs.c relies on vfs_resolve to transform arbitrary input paths into canonical, absolute paths before node lookup proceeds. When an input path does not begin with a leading slash, vfs_resolve prefixes the string with the current working directory of the calling context. Absolute paths bypass this prefix step and resolve directly from the virtual file system root.

During traversal, vfs_resolve parses the path component by component and applies standard normalisation rules. Sequences of repeated slashes are collapsed into a single directory separator. A component consisting of a single dot is discarded, leaving the current traversal position unchanged. A component consisting of two dots pops the most recent segment from the accumulated path, preventing traversal above the root directory by clamping references at the root node. Trailing slashes on non-empty canonical paths are trimmed unless referring explicitly to the root directory itself.

Unit tests for kernel/vfs.c validate this normalisation behaviour across edge cases. Test cases exercise empty components, multiple contiguous slashes such as triple slashes, redundant current-directory dots, and chains of parent-directory lookups that attempt to escape the root boundary. Additional test routines verify that relative inputs combined with nested working directories correctly resolve to the expected absolute targets without memory corruption or buffer overruns.

<!-- drafted by the CIOS dev queue (job #129, model tier mid); needs human review -->
## VFS architecture

The CIOS kernel implements a Virtual File System (VFS) layer in `kernel/vfs.c`, which spans 408 lines. This module provides a unified interface for accessing storage devices and file systems across different hardware architectures. The VFS is designed to be inode-based, allowing the kernel to manage file metadata and data blocks independently of the underlying block device. A central mount table within the VFS tracks active file systems, enabling the kernel to route file operations to the appropriate driver based on the device identifier.

The VFS interacts with specific file system implementations, such as AIFS (CIOS Image File System) found in `kernel/diskfs.c`. This integration allows the kernel to support various storage backends, including NVMe, virtio-blk, and other block devices. The VFS layer abstracts the complexity of disk I/O, providing standard operations like open, read, write, and close to higher-level components such as the shell and process manager. By maintaining a consistent interface, the VFS ensures that applications and kernel services can access files without needing to know the specific characteristics of the underlying hardware.

The design emphasizes portability and modularity. The VFS works in conjunction with the physical memory manager and block device drivers to ensure efficient data transfer. It supports both read-only and read-write operations, depending on the mount options specified during initialization. The inode-based structure facilitates efficient file lookup and management, reducing the overhead associated with file system operations. This architecture supports the broader goals of the CIOS kernel, which aims to provide a lightweight, secure, and portable operating system environment for various computing platforms.
