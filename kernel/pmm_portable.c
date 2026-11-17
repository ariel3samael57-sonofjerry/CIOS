/*
 * Portable physical frame allocator (M1).
 * Uses only arch_hal.h — no arch-private headers.
 * Supports injected memory maps for unit testing.
 */
#include "include/arch_hal.h"
#include <stdint.h>

#define PAGE_SIZE 4096ULL
#define MAX_FRAMES (256ULL * 1024 * 1024 / PAGE_SIZE)  /* up to 256 MiB tracked */
#define BITMAP_WORDS ((MAX_FRAMES + 63) / 64)

static uint64_t bitmap[BITMAP_WORDS];
static uint64_t total_frames;
static uint64_t free_frames;
static uint64_t base_phys; /* first tracked physical address */
static int ready;
static struct arch_mem_region *injected_regions;
static int injected_count;

static void bset(uint64_t i) { bitmap[i >> 6] |= (1ULL << (i & 63)); }
static void bclr(uint64_t i) { bitmap[i >> 6] &= ~(1ULL << (i & 63)); }
static int  btst(uint64_t i) { return (bitmap[i >> 6] >> (i & 63)) & 1; }

void pmm_portable_set_regions(struct arch_mem_region *regions, int count) {
    injected_regions = regions;
    injected_count = count;
}

void pmm_portable_init(void) {
    struct arch_mem_region *regs;
    int n;

    if (injected_regions) {
        regs = injected_regions;
        n = injected_count;
    } else {
        static struct arch_mem_region local_regs[8];
        regs = local_regs;
        n = arch_mem_regions(regs, 8);
    }
    uint64_t i;

    ready = 0;
    total_frames = 0;
    free_frames = 0;
    base_phys = 0;
    for (i = 0; i < BITMAP_WORDS; i++)
        bitmap[i] = ~0ULL; /* all used until we free usable range */

    if (n < 1)
        return;

    /* Take largest usable region, cap at MAX_FRAMES */
    int best = 0;
    for (int r = 1; r < n; r++) {
        if (regs[r].type == 1 && regs[r].length > regs[best].length)
            best = r;
    }
    if (regs[best].type != 1 || regs[best].length < PAGE_SIZE)
        return;

    base_phys = (regs[best].base + PAGE_SIZE - 1) & ~(PAGE_SIZE - 1);
    uint64_t end = regs[best].base + regs[best].length;
    total_frames = (end - base_phys) / PAGE_SIZE;
    if (total_frames > MAX_FRAMES)
        total_frames = MAX_FRAMES;

    /* Reserve first 1 MiB of region for kernel/scratch if base is low;
       for high bases (0x40000000 / 0x80000000) reserve 2 MiB. */
    uint64_t reserve = (2ULL * 1024 * 1024) / PAGE_SIZE;
    if (reserve >= total_frames)
        reserve = total_frames / 4;

    for (i = 0; i < total_frames; i++) {
        if (i < reserve)
            bset(i);
        else
            bclr(i);
    }
    free_frames = total_frames - reserve;
    ready = 1;
}

uint64_t pmm_portable_alloc(void) {
    if (!ready) return 0;
    for (uint64_t i = 0; i < total_frames; i++) {
        if (!btst(i)) {
            bset(i);
            free_frames--;
            return base_phys + i * PAGE_SIZE;
        }
    }
    return 0;
}

void pmm_portable_free(uint64_t paddr) {
    if (!ready || paddr < base_phys) return;
    uint64_t i = (paddr - base_phys) / PAGE_SIZE;
    if (i >= total_frames) return;
    if (btst(i)) {
        bclr(i);
        free_frames++;
    }
}

uint64_t pmm_portable_free_count(void) { return free_frames; }
uint64_t pmm_portable_total_count(void) { return total_frames; }

void pmm_portable_report(void) {
    arch_write("PMM: ");
    if (!ready) {
        arch_write("not ready\n");
        return;
    }
    /* print free/total MiB */
    uint64_t fmi = (free_frames * 4) / 1024;
    uint64_t tmi = (total_frames * 4) / 1024;
    char buf[32];
    int n = 0;
    uint64_t v = fmi;
    if (!v) buf[n++] = '0';
    else {
        char tmp[24]; int t = 0;
        while (v) { tmp[t++] = '0' + (v % 10); v /= 10; }
        while (t--) buf[n++] = tmp[t];
    }
    buf[n] = 0;
    arch_write(buf);
    arch_write(" MiB free / ");
    n = 0; v = tmi;
    if (!v) buf[n++] = '0';
    else {
        char tmp[24]; int t = 0;
        while (v) { tmp[t++] = '0' + (v % 10); v /= 10; }
        while (t--) buf[n++] = tmp[t];
    }
    buf[n] = 0;
    arch_write(buf);
    arch_write(" MiB total\n");
}

int pmm_portable_selftest(void) {
    uint64_t a = pmm_portable_alloc();
    uint64_t b = pmm_portable_alloc();
    if (!a || !b || a == b) return 0;
    pmm_portable_free(a);
    uint64_t c = pmm_portable_alloc();
    return c == a;
}
