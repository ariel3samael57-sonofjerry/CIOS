# Draft Minimal Vfs Interface Spec For M3 

<!-- drafted by the CIOS dev queue (job #3996, model tier large); merged on green CI, reported -->
## Draft minimal VFS interface spec for M3 milestone

This paper design outlines a minimal VFS layer for the M3 milestone in CIOS version 0.99.0. The interface supports core file operations on kernel structures already present in vfs.c, ramfs.c, diskfs.c, ext2.c and fat.c. It defines entry points for mount, open, close, read, write and stat that route through a unified inode and file abstraction. All paths remain within freestanding C11 constraints and target testnet or paper environments only. No mainnet activity, live orders or external keys are involved. The design reuses existing block and console devices from block.c and console.c while keeping heap allocations limited to the slab and pmm allocators. Error handling follows the patterns in panic.c and except.c. The spec prioritizes a small set of calls that can be validated through scheduler metrics and test vectors before any later expansion. Fallback model selection uses the stated chain for generation. Total scope stays under the load guard for t3.micro class runs.
