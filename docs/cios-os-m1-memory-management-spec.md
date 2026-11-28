# CIOS OS: M1 Memory Management Specification

<!-- CIOS queue job #660 (M1, S). Specification only; no code in this job. -->
<!-- Paper/design only. No mainnet, no wallets, no keys, no live trading. -->
<!-- Grounded in origin/main @ 5748efc: kernel/pmm.c, kernel/vmm.c, -->
<!-- kernel/heap.c, kernel/except.c, docs/os/MEMORY.md. -->

## Summary

This is the M1 memory-management specification for the CIOS OS kernel:
a freestanding C11 kernel with a physical frame allocator (PMM), a
paged virtual memory manager (VMM), a kernel heap (`kmalloc`/`kfree`),
and a fault-handling path. M1 delivers a correct, deterministic,
auditable memory subsystem for a small OS — not a general-purpose
server allocator. Everything here is specified against what already
exists in the tree, with the gaps named explicitly as follow-up work.

## Current state (what exists today)

- **PMM** (`kernel/pmm.c`): `pmm_init()`, `pmm_alloc_frame()`,
  `pmm_free_frame()`, `pmm_free_count()` / `pmm_total_count()`,
  `pmm_report()`. Frames are 4 KiB; the kernel footprint is bounded
  by `_kernel_start` / `_kernel_end`. A portable frame allocator
  lives in `kernel/pmm_portable.c`.
- **VMM** (`kernel/vmm.c`): `vmm_init()`, `vmm_map_page()`,
  `vmm_map_2m()`, `vmm_unmap_page()`, `vmm_get_phys()`,
  `vmm_get_cr3()` / `vmm_set_cr3()`, `vmm_create_user_as()`,
  `vmm_map_user_page()`, `vmm_clone_user_as()`,
  `vmm_cow_fault()`, `vmm_user_window_init()`, `vmm_report()`.
  Page tables are 4-level x86_64 (PML4); user mappings carry
  `PTE_U`; copy-on-write pages carry `PTE_COW`.
- **Heap** (`kernel/heap.c`): a free-list kernel heap, `kmalloc()` /
  `kfree()`. The heap grows by allocating a PMM frame and mapping it
  with `vmm_map_page(heap_limit, frame, VMM_WRITE)`.
- **Faults** (`kernel/except.c`): a central `exception_handler()`
  receives CPU exceptions including page faults, but there is no
  dedicated page-fault handler with demand paging yet.
- **Docs** (`docs/os/MEMORY.md`): records the flat-model history,
  the COW-fork design, and the slab-allocator design discussion.
  Note: parts of MEMORY.md describe the kernel as flat-model with no
  VMA subsystem — that predates the current `vmm.c`. This spec
  supersedes those passages where they conflict.

## Goals and non-goals

## Goals (M1)

1. Every allocation path has a defined owner, a defined failure mode,
   and no silent corruption (double-free, use-after-free, overflow
   of a stack into adjacent memory).
2. Kernel stacks are protected: a stack overflow faults instead of
   corrupting neighbouring memory (guard page — see §5).
3. User address spaces are isolated: a user process cannot map or
   touch kernel pages, and one process cannot touch another's pages
   except through explicit shared/COW mappings.
4. All of it is testable on the host gate (freestanding C compiled
   and exercised under the existing test harness).

## Non-goals (M1)

- Demand paging from disk / swap: no swap device, no pager. A fault
  on a genuinely unmapped page is a fatal error for that context.
- A full VMA subsystem with `mmap`/`munmap` file mappings: M1
  specifies the VMA *data model* and the anonymous-mapping path;
  file-backed mappings are M2+.
- NUMA, huge-page promotion policies, memory cgroups, or any
  allocator tuning beyond the size classes in §4.
- No live trading, wallet, or key material ever passes through this
  subsystem; it is kernel memory only.

## Physical memory manager (PMM)

## Specification

- Frame size: 4 KiB (`PAGE_SIZE`). The PMM owns all RAM outside the
  kernel image and reserved regions (multiboot info, ACPI tables,
  framebuffer, DMA windows — enumerated at `pmm_init()` time).
- API (already implemented; this spec freezes it):
  `pmm_init(info)`, `pmm_alloc_frame() -> phys addr or 0`,
  `pmm_free_frame(paddr)`, `pmm_free_count()`, `pmm_total_count()`.
- `pmm_alloc_frame()` returns 0 on exhaustion; callers MUST check.
  No caller may spin forever waiting for a frame.
- `pmm_free_frame()` on an address that was never allocated, or a
  double free, is a kernel bug: in debug builds it panics; in
  release builds it is ignored and counted (`pmm_report()` exposes
  the count). M1 does not require a full frame-ownership bitmap,
  but the implementation must be able to detect the common case
  (free of an address outside RAM or below `_kernel_end`).
- The PMM is the ONLY allocator of physical frames. The heap, the
  VMM page-table walker, and the COW handler all go through it.
- Concurrency: M1 is uniprocessor-first (SMP is a separate milestone,
  docs/os/SMP.md). The PMM's spinlock (see #100, `spin_lock` /
  `spin_unlock` in `arch/x86_64/hal.c`, declared in
  `kernel/include/arch_hal.h`) guards the free list once SMP lands;
  until then a single `pmm_lock` is held across alloc/free and the
  lock must never be held across a page-table walk that can fault.

## Virtual memory manager (VMM)

## Specification

- Page size 4 KiB; 2 MiB large mappings via `vmm_map_2m()` for the
  kernel identity map and the framebuffer only.
- API (already implemented; this spec freezes it):
  `vmm_map_page(virt, phys, flags)`, `vmm_unmap_page(virt)`,
  `vmm_get_phys(virt)`, `vmm_map_user_page(cr3, virt, phys, flags)`,
  `vmm_create_user_as() -> cr3`, `vmm_clone_user_as(parent_cr3)`,
  `vmm_get_cr3()` / `vmm_set_cr3(cr3)`, `vmm_init()`.
- Flags: `PTE_P` (present), `PTE_W` (writable), `PTE_U` (user),
  `PTE_COW` (copy-on-write). Kernel mappings NEVER carry `PTE_U`.
  User mappings NEVER map kernel virtual addresses.
- `vmm_map_page()` on an already-mapped virtual address is an error
  (returns non-zero) — it must not silently replace a mapping.
  `vmm_unmap_page()` on an unmapped address is a no-op returning
  non-zero; it must free the physical frame only if the mapping
  owned it (see §6 on ownership).
- `vmm_create_user_as()` allocates a fresh PML4 and maps the kernel
  half (supervisor-only) plus a minimal user window via
  `vmm_user_window_init()`. The user window is the only user-visible
  region at creation; everything else is added by explicit mapping.
- Page-table pages themselves come from the PMM. A failed
  intermediate-table allocation unwinds cleanly: no half-installed
  mapping is left behind.

## Kernel heap: kmalloc / kfree

## Specification

- API: `void *kmalloc(size_t size)`, `void kfree(void *ptr)` — the
  existing free-list heap in `kernel/heap.c` is the M1
  implementation. This spec defines its contract:
- `kmalloc(0)` returns NULL. `kmalloc()` returns NULL on exhaustion
  (after one retry following a heap grow); callers MUST check.
- The heap grows on demand: on exhaustion it allocates one PMM frame
  and maps it at `heap_limit` with `VMM_WRITE`. Growth failure is
  an allocation failure, not a panic.
- `kfree(NULL)` is a no-op. `kfree()` of a pointer not returned by
  `kmalloc()` is a kernel bug (debug: panic; release: ignore and
  count). Double-free is likewise a bug, detected where cheap
  (free-list membership check on the block header).
- No `krealloc` in M1; callers allocate-then-copy. (Add it in M2 if
  a real caller needs it.)
- The heap is for kernel data structures only — never for user data,
  never for DMA buffers (those go through the PMM directly so the
  driver owns the physical address).

## Slab allocator

## Specification

M1 specifies a slab layer ON TOP of `kmalloc`, not a replacement for
the free-list heap:

- Size classes: 16, 32, 64, 128, 256, 512, 1024, 2048 bytes.
  Requests are rounded up to the next class; requests above 2048
  bytes fall through to `kmalloc()` directly.
- Each slab is one or more 4 KiB frames from the PMM, carved into
  fixed-size objects of one class, with a freelist per slab and a
  per-class partial/full/empty list. Objects are never split and
  never coalesced — that is the point: no external fragmentation
  for the hot small-object paths (process descriptors, file
  descriptors, VMA nodes, scheduler entries).
- API (to be implemented by the M1 slab job):
  `void *slab_alloc(size_t size)`, `void slab_free(void *ptr,
  size_t size)`. The size argument on free is mandatory — the slab
  layer does not store a header in the object, so the caller must
  know the class. (A `slab_alloc`/`slab_free(ptr)` pair that infers
  the class from the address is an M2 refinement.)
- Slab caches are per-CPU once SMP lands; in M1 (uniprocessor) a
  single global cache per class, guarded by the same spinlock
  discipline as the PMM.
- Empty slabs are returned to the PMM when the class has more than
  one empty slab (keeps one spare to avoid alloc/free churn).
- This supersedes the "no slab allocator" passage in
  docs/os/MEMORY.md: the free-list heap remains the backing store,
  and the slab layer is the small-object fast path.

## Page faults

## Specification

- The fault path is `exception_handler()` (`kernel/except.c`) →
  page-fault dispatch. M1 defines the dispatch table; a dedicated
  `page_fault_handler(cr2, err)` is the follow-up implementation job.
- Fault classification from the x86_64 error code: present vs
  not-present, read vs write, user vs supervisor, instruction fetch.
- Dispatch order:
  1. **COW fault** — page present, `PTE_COW`, write access:
     `vmm_cow_fault(cr2, err)` allocates a new frame, copies the
     page, remaps writable. This is the fork path (see
     `vmm_clone_user_as()`); a failed allocation kills the faulting
     process, it does not panic the kernel.
  2. **Guard-page fault** — access to a stack guard page (§5):
     the faulting thread is killed (kernel threads: panic, because
     a kernel stack overflow means the kernel is corrupt — see §5).
  3. **Null / wild access** — faulting address in the first page or
     outside any known mapping: kill the user process; supervisor
     mode: panic.
  4. **Genuinely unmapped, otherwise valid** — M1 has no demand
     paging, so this is case 3. (Demand paging is M2+.)
- A fault in supervisor mode on a kernel address is always a panic:
  the kernel must never survive its own memory bug.
- Every fault is logged (faulting address, error code, CR3, RIP) to
  the kernel journal before the process is killed or the kernel
  panics, so a fault is diagnosable from the log alone.

## Kernel stacks and guard pages

## Specification

- Each thread gets its stack from a dedicated VMM-backed stack
  arena (landed on `ec2/local-main-dec1` by job #11:
  `vmm_alloc_kstack()` in `kernel/vmm.c`, arena base
  `0x40000000`, one fixed slot per thread). The lowest page of each
  slot is left UNMAPPED as a guard page, so a stack overflow faults
  instead of corrupting adjacent memory.
- `thread_create` (`kernel/sched.c`) allocates stacks via
  `vmm_alloc_kstack()`, never via `kmalloc()`. (On `origin/main`
  this is the M1 implementation job that ports #11's design; the
  spec is written so the port is mechanical.)
- Stack size per thread: fixed slot size (M1: 16 KiB — 3 usable
  pages + 1 guard page). No dynamic stack growth in M1; a thread
  that needs more stack is a design error, caught by the guard
  fault.
- A guard-page fault in a kernel thread panics: a kernel stack
  overflow is unrecoverable by definition. A guard-page fault in a
  user thread kills that thread's process.

## mmap / munmap (VMA model)

## Specification

- M1 defines the VMA data model; the syscalls are the M1/M2
  boundary (see below).
- A VMA is `{ start, end, flags, owner }`: a contiguous virtual
  range in one address space with uniform permissions (read/write/
  execute/user) and one owner (anonymous, COW-shared, or device).
  VMAs never overlap within an address space; they are kept in a
  sorted list (or tree, if the count justifies it) per address space.
- Anonymous mappings: `mmap`-style allocation of zero-filled pages,
  backed by PMM frames allocated lazily on first touch (the one
  sanctioned form of lazy allocation in M1 — the fault handler
  allocates the frame, zeroes it, and maps it; failure kills the
  process). This is the ONLY demand-paging in M1, and it is
  anonymous-only.
- `munmap` unmaps the range, frees owned frames, and removes/splits
  the VMA. Unmapping a partial VMA splits it; unmapping a guard
  page is refused (guard pages are not user-mappable).
- File-backed mappings, shared mappings between unrelated processes,
  and `mprotect` are M2+. The VMA struct reserves the fields for
  them (`file`, `offset`) but M1 code must not populate them.
- Syscall surface (M1): `mmap` (anonymous only) and `munmap`.
  Any other flag combination returns `-EINVAL`; a file descriptor
  argument returns `-ENOSYS` until M2.

## Ownership and lifetime rules

- Every mapped page has exactly one owner: the PMM (free), the heap,
  a VMA, a page table, or a stack slot. Ownership is recorded where
  it is cheap (VMA nodes, heap block headers, stack-slot table);
  there is no global reverse map in M1.
- `vmm_unmap_page()` frees the frame only when the caller owns it;
  page-table pages are freed only when their last entry is removed
  (M1 may leak empty intermediate tables — recorded as a known
  limitation, to be fixed when the VMA tree lands).
- On process exit, the address space is torn down in order: unmap
  user VMAs (freeing frames), free the PML4 and intermediate tables,
  then free the process descriptor. A leaked address space is a
  bug, caught by `pmm_report()` frame accounting in tests.

## Testing and acceptance

- Host-gate tests must cover: PMM exhaust/free/double-free
  detection; `kmalloc`/`kfree` round-trip and NULL-on-exhaustion;
  slab size-class rounding and empty-slab return; VMM map/unmap/
  double-map rejection; COW fork then write (child gets a private
  copy, parent unchanged); guard-page fault kills the thread;
  anonymous `mmap`/`munmap` with partial unmap and split; user
  isolation (user code cannot read a kernel-mapped page — fault).
- `pmm_report()` / `vmm_report()` frame accounting must balance
  after every test (no leaked frames).
- Acceptance for the M1 memory milestone: this spec plus the
  implementing jobs, all host-gate GREEN, with the tests above
  passing.

## Open questions / follow-ups

- Intermediate page-table reclamation (leaked empty tables) — M2.
- Per-CPU slab caches — with SMP.
- `krealloc`, `mprotect`, file-backed `mmap` — M2.
- Demand paging from disk / swap — explicitly out of scope until
  a block-device pager exists; do not design for it in M1.
- Stack slot sizing (16 KiB) is a guess; measure deepest kernel
  paths (notably the journal and network paths) before freezing it.
