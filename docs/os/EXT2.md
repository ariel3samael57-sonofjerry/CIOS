# Ext2

<!-- drafted by the CIOS dev queue (job #141, model tier mid); needs human review -->
## ext2 support plan

CIOS 0.99.0 currently uses AIFS, implemented in kernel/diskfs.c, and exposes files through kernel/vfs.c. The block layer in kernel/block.c provides block_dev, with transports in kernel/virtio_blk.c, kernel/virtio_blk_pci.c, and kernel/nvme.c. An ext2 driver should be added as a new kernel source file and registered with the VFS as a mountable file system. The first milestone is read-only support. It should validate the ext2 superblock, including the 0xEF53 magic, block size, inode size, and group count; read group descriptors; resolve inode numbers; and traverse directory entries. File reads should cover direct, singly indirect, doubly indirect, and triply indirect block maps. The driver should use the existing block_dev read path and must not bypass kernel/block.c.

The second milestone is write support. It should allocate and free blocks and inodes, update block and inode bitmaps, adjust group descriptor free counts, write inodes, and create or remove directory entries. Because ext2 has no journal, kernel/journal.c is not required for the initial ext2 path. Writes should be ordered so that metadata is consistent after a crash, and the driver should report errors through the VFS.

The third milestone is integration and testing. The shell in kernel/shell.c should gain mount and unmount commands for ext2 images. Tests should use small ext2 images on virtio-blk and NVMe devices under QEMU, covering mount, directory listing, file read, file write, and remount. The plan should remain paper/testnet only and must not add live wallet or trading behavior.
