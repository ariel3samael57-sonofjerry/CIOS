# Cios Bases Filesystem Storage Stack

<!-- drafted by the CIOS dev queue (job #15370, model tier mid); merged on green CI, reported -->
## Design

The CIOS storage stack separates logical file access from physical block device management. The Virtual File System (VFS) layer provides a unified interface for opening, reading, and writing files, abstracting the underlying storage medium. This allows user-space applications to interact with files without knowledge of the specific driver or hardware.

Below the VFS, the kernel supports multiple filesystem implementations. The AIFS (CIOS Image File System) is the primary native format, optimized for the kernel image and initial boot process. For compatibility and data persistence, the kernel includes drivers for ext2 and FAT. These drivers translate VFS requests into block-level operations, handling directory structures, inode management, and cluster allocation specific to each format.

Block device access is abstracted by the block layer, which manages request queues and I/O scheduling. Drivers for specific hardware interfaces include virtio-blk for virtualized environments, AHCI for standard SATA controllers, and USB Mass Storage for peripheral devices. Each driver implements a common block device interface, allowing the filesystem layer to issue read and write commands without hardware-specific logic.

The design prioritizes modularity and safety. Filesystem drivers are isolated, preventing bugs in one format from affecting others. The block layer ensures that I/O requests are properly sequenced and that device state is managed correctly. This layered approach enables the kernel to support diverse storage media while maintaining a consistent and secure interface for higher-level system components.
