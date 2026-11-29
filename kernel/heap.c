#include "include/kernel.h"
#include "include/slab.h"

/*
 * Simple free-list kernel heap.
 * Blocks are page-backed and grow by allocating physical frames via PMM
 * and mapping them with VMM. Each block has a header:
 *
 *   [size | free | next] [payload...]
 *
 * M1 slab fast path (CIOS queue job #75): kmalloc() routes requests
 * of SLAB_MAX_SIZE (2 KiB) or less through the slab allocator
 * (kernel/slab.c: size classes 16..2048, one 4 KiB page per slab).
 * Larger requests use the free-list heap below. kfree() routes by
 * address: pointers inside the slab arena go back to the slab, all
 * others are heap blocks. If the slab is exhausted, kmalloc falls
 * through to the heap so the allocation can still succeed.
 */

#define HEAP_ALIGN      16ULL
#define HEAP_MIN_BLOCK  32ULL
#define HEAP_MAGIC      0xA105C0DEULL

struct block {
    uint64_t size;          /* payload size */
    uint64_t free;          /* 1 = free */
    uint64_t magic;
    struct block *next;
};

static struct block *free_list;
static uint64_t heap_used;
static uint64_t heap_total;
static uint64_t heap_base;
static uint64_t heap_limit;

static inline size_t align_up(size_t x) {
    return (x + HEAP_ALIGN - 1) & ~(HEAP_ALIGN - 1);
}

static void *grow_heap(size_t need) {
    /* Allocate enough 4 KiB pages to satisfy need + header */
    size_t total = align_up(need + sizeof(struct block));
    size_t pages = (total + 4095) / 4096;
    if (pages < 1) pages = 1;

    uint64_t start = heap_limit;
    for (size_t i = 0; i < pages; i++) {
        uint64_t frame = pmm_alloc_frame();
        if (!frame)
            return 0;
        if (vmm_map_page(heap_limit, frame, VMM_WRITE) != 0)
            return 0;
        heap_limit += 4096;
        heap_total += 4096;
    }

    struct block *b = (struct block *)start;
    b->size  = (pages * 4096) - sizeof(struct block);
    b->free  = 1;
    b->magic = HEAP_MAGIC;
    b->next  = free_list;
    free_list = b;
    return b;
}

void heap_init(void) {
    /*
     * Start the heap in a high canonical region so it never collides
     * with identity-mapped low memory or the kernel image.
     */
    heap_base  = 0x20000000ULL;
    heap_limit = heap_base;
    free_list  = 0;
    heap_used  = 0;
    heap_total = 0;

    /* Slab caches live in their own arena (0x30000000); init them
     * here so kmalloc can route small requests from the start.
     * slab_init() is idempotent and slab_alloc() also lazy-inits,
     * so this is safe even if heap_init() runs twice. */
    slab_init();

    /* Pre-grow a small initial region */
    grow_heap(64 * 1024);
}

void *kmalloc(size_t size) {
    if (!size)
        return 0;
    size = align_up(size);
    if (size < HEAP_MIN_BLOCK)
        size = HEAP_MIN_BLOCK;

    /* M1 slab fast path (job #75): small objects from the slab. */
    if (size <= SLAB_MAX_SIZE) {
        void *p = slab_alloc(size);
        if (p)
            return p;
        /* Slab exhausted: fall through to the free-list heap. */
    }

    struct block *prev = 0;
    struct block *cur  = free_list;

    while (cur) {
        if (cur->magic != HEAP_MAGIC)
            kernel_panic("heap corruption");
        if (cur->free && cur->size >= size) {
            /* Split if leftover is useful */
            if (cur->size >= size + sizeof(struct block) + HEAP_MIN_BLOCK) {
                struct block *n = (struct block *)((uint8_t *)cur +
                                  sizeof(struct block) + size);
                n->size  = cur->size - size - sizeof(struct block);
                n->free  = 1;
                n->magic = HEAP_MAGIC;
                n->next  = cur->next;
                cur->size = size;
                cur->next = n;
            }
            cur->free = 0;
            heap_used += cur->size + sizeof(struct block);

            /* Unlink from free list */
            if (prev)
                prev->next = cur->next;
            else
                free_list = cur->next;
            cur->next = 0;
            return (void *)(cur + 1);
        }
        prev = cur;
        cur  = cur->next;
    }

    /* Need more memory */
    if (!grow_heap(size))
        return 0;
    return kmalloc(size);   /* retry once */
}

void *kcalloc(size_t n, size_t size) {
    size_t total = n * size;
    void *p = kmalloc(total);
    if (p) {
        uint8_t *b = p;
        for (size_t i = 0; i < total; i++)
            b[i] = 0;
    }
    return p;
}

void kfree(void *ptr) {
    if (!ptr)
        return;
    /* Slab objects carry no heap block header; route them back to
     * the slab by address (job #75). */
    if (slab_owns(ptr)) {
        slab_free(ptr);
        return;
    }
    struct block *b = ((struct block *)ptr) - 1;
    if (b->magic != HEAP_MAGIC)
        kernel_panic("kfree: bad magic");
    if (b->free)
        return;             /* double free */

    b->free = 1;
    heap_used -= b->size + sizeof(struct block);
    b->next = free_list;
    free_list = b;
}

void heap_report(void) {
    console_write("Heap: ");
    console_write_dec(heap_used / 1024);
    console_write(" KiB used / ");
    console_write_dec(heap_total / 1024);
    console_write(" KiB total\n");
    slab_report();
}
