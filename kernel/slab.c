#include "include/slab.h"
#include "include/kernel.h"

#if !defined(__x86_64__) && !defined(__amd64__)
#include "include/arch_hal.h"
#endif

/*
 * M1 slab allocator (CIOS queue job #75).
 *
 * One 4 KiB slab page per class entry, carved into fixed-size
 * objects with an intrusive freelist (the first 8 bytes of a free
 * slot hold the next free slot). See kernel/include/slab.h for the
 * design, the M1 spec contract, and the known limitations.
 */

#define SLAB_PAGE_SIZE  4096ULL
#define SLAB_MAGIC      0x51A8B10CU
#define SLAB_ARENA_BASE 0x30000000ULL

static const size_t slab_class_sizes[SLAB_NUM_CLASSES] = {
    16, 32, 64, 128, 256, 512, 1024, 2048
};

struct slab_page {
    uint32_t magic;       /* SLAB_MAGIC */
    uint32_t class_idx;   /* index into slab_class_sizes[] */
    uint32_t free_count;  /* free objects on this page */
    uint32_t total_objs;  /* objects carved from this page */
    uint64_t phys;        /* backing frame (x86_64: for pmm_free_frame) */
    struct slab_page *next;
    void *freelist;       /* intrusive: first word of a free slot */
};

/* Objects start 16-byte aligned after the header. */
#define SLAB_HDR_SIZE (((sizeof(struct slab_page)) + 15u) & ~15u)

static struct slab_page *slab_caches[SLAB_NUM_CLASSES];
static uint64_t slab_arena_next;  /* x86_64 only: next arena VA */
static int slab_ready;

void slab_init(void) {
    if (slab_ready)
        return;
    for (int i = 0; i < SLAB_NUM_CLASSES; i++)
        slab_caches[i] = 0;
    slab_arena_next = SLAB_ARENA_BASE;
    slab_ready = 1;
}

static int slab_class_for(size_t size) {
    for (int i = 0; i < SLAB_NUM_CLASSES; i++) {
        if (size <= slab_class_sizes[i])
            return i;
    }
    return -1;
}

/* Allocate one backing page and return its address (plus its
 * physical address for the free path). */
static struct slab_page *slab_page_alloc(uint64_t *phys_out) {
#if defined(__x86_64__) || defined(__amd64__)
    uint64_t frame = pmm_alloc_frame();
    if (!frame)
        return 0;
    uint64_t va = slab_arena_next;
    if (vmm_map_page(va, frame, VMM_WRITE) != 0) {
        pmm_free_frame(frame);
        return 0;
    }
    slab_arena_next += SLAB_PAGE_SIZE;
    *phys_out = frame;
    return (struct slab_page *)(uintptr_t)va;
#else
    /* Early aarch64/riscv64 ports run with the MMU off, so a frame
     * from the portable PMM is directly addressable. */
    uint64_t p = pmm_portable_alloc();
    if (!p)
        return 0;
    *phys_out = p;
    return (struct slab_page *)(uintptr_t)p;
#endif
}

static void slab_page_free(struct slab_page *pg) {
#if defined(__x86_64__) || defined(__amd64__)
    /* Save the frame first: vmm_unmap_page() unmaps the page the
     * header itself lives in, so pg must not be read afterwards. */
    uint64_t phys = pg->phys;
    uint64_t va = (uint64_t)(uintptr_t)pg;
    vmm_unmap_page(va);
    pmm_free_frame(phys);
#else
    pmm_portable_free(pg->phys);
#endif
}

static struct slab_page *slab_new_page(unsigned class_idx) {
    uint64_t phys = 0;
    struct slab_page *pg = slab_page_alloc(&phys);
    if (!pg)
        return 0;
    size_t obj_size = slab_class_sizes[class_idx];
    uint32_t total = (uint32_t)((SLAB_PAGE_SIZE - SLAB_HDR_SIZE) / obj_size);
    pg->magic = SLAB_MAGIC;
    pg->class_idx = class_idx;
    pg->free_count = total;
    pg->total_objs = total;
    pg->phys = phys;
    pg->next = 0;
    pg->freelist = 0;
    uint8_t *slot = (uint8_t *)pg + SLAB_HDR_SIZE;
    for (uint32_t i = 0; i < total; i++) {
        uint8_t *obj = slot + (size_t)i * obj_size;
        void *next = (i + 1 < total)
            ? (void *)(slot + (size_t)(i + 1) * obj_size) : 0;
        *(void **)obj = next;
    }
    pg->freelist = (void *)slot;
    return pg;
}

void *slab_alloc(size_t size) {
    if (!size)
        return 0;
    if (!slab_ready)
        slab_init();
    int ci = slab_class_for(size);
    if (ci < 0)
        return 0;  /* above the largest class: caller falls through */
    struct slab_page *pg = slab_caches[ci];
    while (pg && !pg->freelist)
        pg = pg->next;
    if (!pg) {
        pg = slab_new_page((unsigned)ci);
        if (!pg)
            return 0;
        pg->next = slab_caches[ci];
        slab_caches[ci] = pg;
    }
    void *obj = pg->freelist;
    pg->freelist = *(void **)obj;
    pg->free_count--;
    return obj;
}

void slab_free(void *ptr) {
    if (!ptr || !slab_ready)
        return;
    struct slab_page *pg =
        (struct slab_page *)((uintptr_t)ptr & ~(uintptr_t)(SLAB_PAGE_SIZE - 1));
    if (pg->magic != SLAB_MAGIC)
        return;  /* not a slab object: ignore, do not corrupt */
    /* Double free: silently ignore (matches kfree's behaviour). */
    for (void *f = pg->freelist; f; f = *(void **)f) {
        if (f == ptr)
            return;
    }
    *(void **)ptr = pg->freelist;
    pg->freelist = ptr;
    pg->free_count++;
    if (pg->free_count == pg->total_objs) {
        /* Page is empty: return it to the PMM if the class keeps
         * another empty page as its spare (M1 spec). */
        int other_empty = 0;
        for (struct slab_page *q = slab_caches[pg->class_idx]; q; q = q->next) {
            if (q != pg && q->free_count == q->total_objs) {
                other_empty = 1;
                break;
            }
        }
        if (other_empty) {
            struct slab_page **link = &slab_caches[pg->class_idx];
            while (*link && *link != pg)
                link = &(*link)->next;
            if (*link)
                *link = pg->next;
            slab_page_free(pg);
        }
    }
}

void slab_free_sized(void *ptr, size_t size) {
    if (!ptr || !size || !slab_ready)
        return;
    int ci = slab_class_for(size);
    if (ci < 0)
        return;
    struct slab_page *pg =
        (struct slab_page *)((uintptr_t)ptr & ~(uintptr_t)(SLAB_PAGE_SIZE - 1));
    if (pg->magic != SLAB_MAGIC || pg->class_idx != (uint32_t)ci)
        return;  /* size does not match the object's class: ignore */
    slab_free(ptr);
}

int slab_owns(const void *ptr) {
    if (!ptr || !slab_ready)
        return 0;
#if defined(__x86_64__) || defined(__amd64__)
    /* Range check only; never dereferences `ptr`. A stale pointer
     * to a page already returned to the PMM still tests true by
     * range, but that page is unmapped, so slab_free() faults
     * rather than corrupting the allocator (see slab.h). */
    uintptr_t a = (uintptr_t)ptr;
    return a >= (uintptr_t)SLAB_ARENA_BASE &&
           a < (uintptr_t)slab_arena_next;
#else
    for (int i = 0; i < SLAB_NUM_CLASSES; i++) {
        for (struct slab_page *pg = slab_caches[i]; pg; pg = pg->next) {
            uintptr_t base = (uintptr_t)pg;
            uintptr_t a = (uintptr_t)ptr;
            if (a >= base && a < base + SLAB_PAGE_SIZE)
                return 1;
        }
    }
    return 0;
#endif
}

#if !defined(__x86_64__) && !defined(__amd64__)
static void slab_write_dec(uint64_t v) {
    char tmp[24];
    int t = 0;
    if (!v) {
        arch_write("0");
        return;
    }
    while (v) {
        tmp[t++] = (char)('0' + (v % 10));
        v /= 10;
    }
    while (t > 0) {
        t--;
        char c[2];
        c[0] = tmp[t];
        c[1] = 0;
        arch_write(c);
    }
}
#endif

void slab_report(void) {
    if (!slab_ready) {
#if defined(__x86_64__) || defined(__amd64__)
        console_write("Slab: not initialised\n");
#else
        arch_write("Slab: not initialised\n");
#endif
        return;
    }
    for (int i = 0; i < SLAB_NUM_CLASSES; i++) {
        uint32_t pages = 0;
        uint32_t used = 0;
        for (struct slab_page *pg = slab_caches[i]; pg; pg = pg->next) {
            pages++;
            used += pg->total_objs - pg->free_count;
        }
        if (!pages)
            continue;
#if defined(__x86_64__) || defined(__amd64__)
        console_write("Slab: class ");
        console_write_dec(slab_class_sizes[i]);
        console_write(" objs used=");
        console_write_dec(used);
        console_write(" pages=");
        console_write_dec(pages);
        console_write("\n");
#else
        arch_write("Slab: class ");
        slab_write_dec(slab_class_sizes[i]);
        arch_write(" objs used=");
        slab_write_dec(used);
        arch_write(" pages=");
        slab_write_dec(pages);
        arch_write("\n");
#endif
    }
}
