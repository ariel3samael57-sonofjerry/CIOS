#pragma once
#include "types.h"

/*
 * M1 slab allocator (CIOS queue job #75).
 *
 * Minimal real slab layer for small kernel objects, per the M1
 * memory-management spec (docs/cios-os-m1-memory-management-spec.md
 * section "Slab allocator"):
 *
 *   - Size classes: 16, 32, 64, 128, 256, 512, 1024, 2048 bytes.
 *     Requests round up to the next class; requests above 2048 bytes
 *     are NOT served by the slab (slab_alloc returns NULL) and the
 *     caller (kmalloc) falls through to the free-list heap.
 *   - Each slab is one 4 KiB frame from the PMM, carved into
 *     fixed-size objects of one class, with an intrusive freelist.
 *     Objects are never split and never coalesced.
 *   - Empty slabs are returned to the PMM when the class has more
 *     than one empty slab (one spare is kept).
 *   - M1 is uniprocessor: one global cache per class, no locking.
 *     Per-CPU caches and locking are SMP follow-ups (M2).
 *
 * Backing pages:
 *   - x86_64: a PMM frame mapped with vmm_map_page() into a dedicated
 *     slab arena starting at SLAB_ARENA_BASE (0x30000000). The heap
 *     lives at 0x20000000, so the arena leaves the heap 256 MiB of
 *     headroom. Returned pages are unmapped with vmm_unmap_page().
 *   - aarch64 / riscv64: the early ports run with the MMU off, so a
 *     frame from pmm_portable_alloc() is directly addressable
 *     (physical == virtual) and needs no mapping.
 *
 * Class lookup on free: every slab page carries a header recording
 * its class, so slab_free() infers the class from the address.
 * That is what lets kfree(ptr) -- which has no size argument --
 * route slab pointers correctly. slab_free_sized() is the spec API
 * (size mandatory); it verifies the size matches the page's class.
 *
 * The slab is self-initialising: slab_alloc()/slab_free() call
 * slab_init() on first use, so it is safe even if heap_init() (which
 * also calls slab_init()) has not run yet. slab_init() is idempotent.
 *
 * Known M1 limitations (documented, not hidden):
 *   - No double-free detection beyond a freelist membership scan
 *     (a double free is silently ignored, matching the heap's
 *     forgiving kfree behaviour).
 *   - A stale pointer to a page already returned to the PMM is a
 *     caller bug: on x86_64 the page is unmapped, so freeing it
 *     faults instead of corrupting the allocator.
 *   - The x86_64 arena virtual range is never reused after a page
 *     is returned (arena_next only grows); the range is large
 *     (0x30000000 up) and M1 churn is small.
 *   - The old frame behind a COW break is not freed here; that is
 *     the PMM refcount job (#83), not the slab.
 */

#define SLAB_MAX_SIZE   2048
#define SLAB_NUM_CLASSES 8

/* Initialise the slab caches. Idempotent; safe to call twice. */
void  slab_init(void);

/* Allocate one object of at least `size` bytes (rounded up to the
 * next size class). Returns NULL for size == 0, for size >
 * SLAB_MAX_SIZE, or when the PMM is out of frames. */
void *slab_alloc(size_t size);

/* Free an object allocated by slab_alloc(). The class is inferred
 * from the slab page header. Silently ignores NULL, pointers that
 * are not slab objects, and double frees. */
void  slab_free(void *ptr);

/* Spec API: free with the size the caller allocated. The size must
 * round to the same class the object came from; a mismatch is
 * ignored instead of corrupting the freelist. */
void  slab_free_sized(void *ptr, size_t size);

/* True when `ptr` points inside a live slab page (x86_64: inside
 * the slab arena range; other arches: inside a known slab page).
 * Used by kfree() to decide slab vs free-list heap. Never
 * dereferences `ptr` itself on x86_64. */
int   slab_owns(const void *ptr);

/* Print per-class usage to the console. */
void  slab_report(void);
