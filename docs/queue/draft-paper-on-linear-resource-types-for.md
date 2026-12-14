# Draft Paper On Linear Resource Types For

<!-- drafted by the CIOS dev queue (job #11582, model tier large); merged on green CI, reported -->
## Draft paper on linear resource types for future CIOS contracts

Linear resource types offer a compile-time discipline for managing kernel objects exactly once. In CIOS 0.99.0 the heap allocator in kernel/heap.c and the virtual file system in kernel/vfs.c already track ownership through manual reference counts. A linear-type layer would replace those counts with affine or linear qualifiers so that a block descriptor or file handle cannot be duplicated or dropped without an explicit consume operation. 

The paper examines how such qualifiers integrate with the existing slab caches in kernel/slab.c and the process table in kernel/proc.c. Each resource would carry a static token that the type checker consumes on transfer or release. This approach eliminates double-free paths observed in current free-list walks and guarantees that every allocation from kernel/pmm.c reaches a matching deallocation. 

Because the kernel remains freestanding C11, the proposal maps linear rules onto existing attribute annotations rather than language extensions. Test vectors would exercise the new discipline on the buffer cache in kernel/bcache.c and the socket layer in kernel/socket.c. The document records expected failure modes when linear rules are omitted and outlines verification steps that keep all changes within paper or testnet boundaries.
