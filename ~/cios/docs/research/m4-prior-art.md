# M4 Prior Art

<!-- drafted by the CIOS dev queue (job #612, model tier mid); merged on green CI, reported -->
## Research: prior art and design options for VFS and a real file system (CIOS M4)

The Linux VFS provides a well-tested abstraction layer with inode structures, file operations tables and a mount namespace. Its design separates generic path resolution from filesystem-specific code, allowing drivers such as ext4, btrfs and tmpfs to plug in with minimal kernel impact. seL4 adopts a capability-based VFS where each file object is a capability, emphasizing fine-grained access control and formal verification. Redox OS implements a Rust-centric VFS that mirrors Unix semantics but uses a single unified vnode type and a small set of traits for read, write and metadata. Haiku follows the BeOS model with a BNode interface and a simple file system hierarchy, focusing on low overhead and easy porting. The BSD families (FreeBSD, NetBSD, OpenBSD) share a common VFS layer that supports vnode operations, a unified name cache and a clean separation of mount points from the global namespace.

For CIOS M4 a minimal design should combine the simplicity of Haiku's BNode with the extensibility of Linux's file-ops table. A small inode struct can hold a device pointer, size and flags; a static table of function pointers implements open, read, write, close and ioctl. Mount points can be represented by a linked list of root vnodes, each tagged with a filesystem type identifier. This approach limits code size, fits the freestanding C11 constraints and leaves room for future capability extensions if needed.

## Proposed roadmap items
- Define VFS interface: specify inode layout, file operation callbacks and mount API in one line.  
- Implement a generic vnode struct and static file-ops table for a simple in-memory filesystem.  
- Add mount management: linked list of root vnodes with filesystem type identifiers.  
- Port the AIFS image file system driver to use the new VFS layer.  
- Write unit tests for path resolution, open/read/write and unmount scenarios.
