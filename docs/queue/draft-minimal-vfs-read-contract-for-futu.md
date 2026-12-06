# Draft Minimal Vfs Read Contract For Futu

<!-- drafted by the CIOS dev queue (job #3103, model tier large); merged on green CI, reported -->
## Draft minimal VFS read contract for future M3

This section outlines a minimal read contract for the VFS layer targeted at milestone M3. The contract focuses on kernel/vfs.c interactions with existing filesystems such as ramfs.c, ext2.c, fat.c, and diskfs.c. It defines a single read path that accepts an inode, offset, and length then returns bytes read or an error code. All operations remain within the freestanding C11 kernel sources under kernel/. No device writes or live storage changes occur. The design limits scope to read-only calls that can be tested against block.c and virtio_blk.c abstractions. Error handling stays uniform across console.c output and proc.c status reporting. Future integration with shell.c will expose the contract through existing command paths only. All work stays on paper or testnet setups with no external network or wallet references. The contract avoids new data structures and reuses current inode and file types from vfs.c. Implementation order prioritizes a single successful test vector before any expansion.
