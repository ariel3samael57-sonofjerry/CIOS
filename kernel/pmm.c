#include "include/kernel.h"

#define PAGE_SIZE 4096ULL

extern char _kernel_start[], _kernel_end[];

struct mb2_tag {
    uint32_t type;
    uint32_t size;
};

struct mb2_mmap_ent {
    uint64_t addr;
    uint64_t len;
    uint32_t type;
    uint32_t reserved;
};

struct mb2_tag_mmap {
    uint32_t type;
    uint32_t size;
    uint32_t entry_size;
    uint32_t entry_version;
    struct mb2_mmap_ent entries[];
};

static uint8_t  *bitmap;
static uint64_t  total_frames;
static uint64_t  free_frames;
static uint64_t  bitmap_bytes;
static uint64_t  hint;
static uint32_t *refcounts;

static inline void mark_used(uint64_t f)   { bitmap[f >> 3] |=  (1u << (f & 7)); }
static inline void mark_free(uint64_t f)   { bitmap[f >> 3] &= ~(1u << (f & 7)); }
static inline int  is_used(uint64_t f)     { return bitmap[f >> 3] & (1u << (f & 7)); }

static uint64_t up(uint64_t x)   { return (x + PAGE_SIZE - 1) & ~(PAGE_SIZE - 1); }
static uint64_t down(uint64_t x) { return x & ~(PAGE_SIZE - 1); }

static struct mb2_tag_mmap *find_mmap(uint64_t info) {
    struct mb2_tag *t = (struct mb2_tag *)(info + 8);
    while (t->type != 0) {
        if (t->type == 6)
            return (struct mb2_tag_mmap *)t;
        t = (struct mb2_tag *)((uint8_t *)t + ((t->size + 7) & ~7u));
    }
    return 0;
}

static void mark_range(uint64_t start, uint64_t end, int free) {
    for (uint64_t f = start / PAGE_SIZE; f < end / PAGE_SIZE && f < total_frames; f++) {
        if (free)
            mark_free(f);
        else
            mark_used(f);
    }
}

void pmm_init(uint64_t info) {
    struct mb2_tag_mmap *mm = find_mmap(info);
    if (!mm) {
        console_write("PMM: no Multiboot2 memory map\n");
        kernel_panic("PMM init failed");
    }

    uint8_t *end = (uint8_t *)mm + mm->size;
    uint64_t top = 0;

    /* Highest usable physical address */
    for (uint8_t *p = (uint8_t *)mm->entries; p < end; p += mm->entry_size) {
        struct mb2_mmap_ent *e = (struct mb2_mmap_ent *)p;
        if (e->type == 1 && e->addr + e->len > top)
            top = e->addr + e->len;
    }

    total_frames = top / PAGE_SIZE;
    bitmap_bytes = (total_frames + 7) / 8;

    /* Place bitmap and refcounts after kernel image and Multiboot info */
    uint64_t info_end = info + *(uint32_t *)info;
    uint64_t place = up((uint64_t)_kernel_end > info_end ?
                        (uint64_t)_kernel_end : info_end);
    bitmap = (uint8_t *)place;
    uint64_t refcount_bytes = total_frames * sizeof(uint32_t);
    refcounts = (uint32_t *)(place + bitmap_bytes);

    /* Everything used, then free available regions */
    for (uint64_t i = 0; i < bitmap_bytes; i++)
        bitmap[i] = 0xFF;

    for (uint8_t *p = (uint8_t *)mm->entries; p < end; p += mm->entry_size) {
        struct mb2_mmap_ent *e = (struct mb2_mmap_ent *)p;
        if (e->type == 1)
            mark_range(up(e->addr), down(e->addr + e->len), 1);
    }

    /* Reserve low 1 MiB, kernel, Multiboot info, and the bitmap itself */
    mark_range(0, 0x100000, 0);
    mark_range(down((uint64_t)_kernel_start), up((uint64_t)_kernel_end), 0);
    mark_range(down(info), up(info_end), 0);
    mark_range(place, up(place + bitmap_bytes + refcount_bytes), 0);
    for (uint64_t i = 0; i < total_frames; i++) refcounts[i] = 0;

    free_frames = 0;
    for (uint64_t f = 0; f < total_frames; f++)
        if (!is_used(f))
            free_frames++;

    hint = 0;
}

uint64_t pmm_alloc_frame(void) {
    for (uint64_t n = 0; n < total_frames; n++) {
        uint64_t f = (hint + n) % total_frames;
        if (!is_used(f)) {
            mark_used(f);
            free_frames--;
            refcounts[f] = 1;
            hint = f + 1;
            return f * PAGE_SIZE;
        }
    }
    return 0;
}

void pmm_free_frame(uint64_t paddr) {
    uint64_t f = paddr / PAGE_SIZE;
    if (f >= total_frames || !is_used(f))
        return;
    if (refcounts[f] > 0)
        refcounts[f]--;
    if (refcounts[f] == 0) {
        mark_free(f);
        free_frames++;
        if (f < hint)
            hint = f;
    }
}

uint64_t pmm_free_count(void)  { return free_frames; }
uint64_t pmm_total_count(void) { return total_frames; }

void pmm_report(void) {
    console_write("PMM: ");
    console_write_dec(pmm_free_count() * 4 / 1024);
    console_write(" MiB free / ");
    console_write_dec(pmm_total_count() * 4 / 1024);
    console_write(" MiB total\n");
}
