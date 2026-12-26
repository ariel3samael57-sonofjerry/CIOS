# M1 Prior Art

<!-- drafted by the CIOS dev queue (job #591, model tier mid); merged on green CI, reported -->
## Research: prior art and design options for Memory management (CIOS M1)

CIOS 0.99.0 already has a small memory base: kernel/pmm.c and kernel/pmm_portable.c provide physical frame allocation, kernel/vmm.c provides virtual memory mapping, and kernel/heap.c provides a simple free-list kernel heap. M1 should preserve that shape and avoid a large VM subsystem.

Prior art offers useful constraints. Linux shows the value of separating physical page allocation from virtual mapping, but its buddy allocator, reclaim, swap, and demand paging are too large for M1. seL4 uses capability-based untyped memory and a formally verified small kernel; CIOS can borrow the idea of explicit ownership and simple invariants without adopting a full capability system. Redox and Haiku show microkernel and hybrid desktop approaches with user-space memory services and slab-style allocation; these are useful references but exceed M1 scope. The BSDs show compact vm_map and UVM-style designs, yet still assume richer paging and fault handling than CIOS needs now.

Recommended minimal CIOS design: keep the portable physical frame allocator as the M1 foundation, add a bitmap or free-list frame tracker with clear ownership, expose a narrow map/unmap API in kernel/vmm.c, and keep kernel/heap.c as a simple kernel-only allocator. Do not add demand paging, swap, copy-on-write, or a user-space allocator in M1. Document invariants and test the allocator on paper and in test vectors before any boot work.

## Proposed roadmap items

- Document frame allocator invariants: Record ownership, alignment, and free-list rules for kernel/pmm_portable.c.
- Define minimal vmm API: Specify map, unmap, and permission checks for kernel/vmm.c without demand paging.
- Review heap boundaries: Confirm kernel/heap.c remains kernel-only and does not overlap frame metadata.
- Prepare paper test vectors: Add allocator and mapping cases that run without EC2 OS image boot.
- Schedule repository actions after 2026-12-01 06:00 ET: Keep this milestone paper-only and avoid push, PR, or merge until the freeze lifts.
