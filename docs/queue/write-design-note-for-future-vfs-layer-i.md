# Write Design Note For Future Vfs Layer I

<!-- drafted by the CIOS dev queue (job #2792, model tier large); merged on green CI, reported -->
## Design Note for Future VFS Layer in Skynet M3

This note outlines research directions for an evolved VFS layer targeted at Skynet M3. Current kernel/vfs.c provides 408 lines of core structures for inode, file, and mount operations. Analysis of related files such as kernel/ramfs.c, kernel/ext2.c, kernel/fat.c, and kernel/diskfs.c shows consistent patterns in block access and directory handling. Future work should examine portable abstractions that support multiple architectures without altering existing drivers.

Key research areas include unified error paths across filesystems, improved reference counting for open files, and integration points with kernel/proc.c for process-local views. Buffer cache interactions from kernel/bcache.c and block device registration in kernel/block.c warrant review for latency reduction. All evaluation remains on paper or testnet setups. No production deployments or external keys are involved. The plan prioritizes measurable milestones such as M6 and M9 before any implementation steps.
