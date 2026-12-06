/* Host test for the D10 slice A logic in kernel/fb_hal.c (job #2501). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../kernel/include/fb_hal.h"

static int fails;
#define CHECK(c, m) do { if (!(c)) { fprintf(stderr, "FAIL: %s\n", m); fails++; } } while (0)

struct __attribute__((packed)) tag {
    uint32_t type, size; uint64_t addr; uint32_t pitch, width, height;
    uint8_t bpp, fb_type; uint16_t rsv; uint8_t rp, rs, gp, gs, bp, bs;
};

static void *pages[8]; static int npages, fail_alloc_after = 100;
static void *alloc_page(void) {
    if (npages >= fail_alloc_after || npages >= 8) return NULL;
    void *p = aligned_alloc(4096, 4096); memset(p, 0, 4096); return pages[npages++] = p;
}

int main(void) {
    struct fb_mode m;
    struct tag t = {8, sizeof(struct tag), 0x480000000ull, 7680, 1920, 1080, 32, 1, 0, 16, 8, 8, 8, 0, 8};
    CHECK(fb_mode_from_mb2_tag(&t, sizeof t, &m) == 0, "1080p32 above 4 GiB accepted");
    CHECK(m.phys == 0x480000000ull && m.width == 1920 && m.pitch == 7680 && m.r_pos == 16 && m.b_size == 8, "fields");
    struct tag u = t; u.bpp = 8;   CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == -3, "8 bpp refused");
    u = t; u.fb_type = 0;          CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == -2, "indexed refused");
    u = t; u.pitch = 1920 * 3;     CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == -5, "short pitch refused");
    u = t; u.addr = 0;             CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == -4, "null base refused");
    u = t; u.rp = 30;              CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == -7, "mask outside bpp refused");
    u = t; u.bpp = 16; u.pitch = 3840; u.rp = 11; u.rs = 5; u.gp = 5; u.gs = 6; u.bp = 0; u.bs = 5;
    CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == 0 && m.g_size == 6, "RGB565 accepted");
    u = t; u.type = 5;             CHECK(fb_mode_from_mb2_tag(&u, sizeof u, &m) == -1, "wrong tag type");
    CHECK(fb_mode_from_mb2_tag(&t, 16, &m) == -1, "short tag");

    /* PAT: power-on default 0x0007040600070406 -> entry 1 becomes WC (01) */
    CHECK(fb_pat_with_wc(0x0007040600070406ull) == 0x0007040600070106ull, "PAT entry 1 = WC");

    /* PDE: 2 MiB, NX, PWT only for WC (PAT index 1); PCD|PWT for UC */
    uint64_t pde = fb_pde_value(0x480200000ull, 1);
    CHECK(pde == (0x480200000ull | 0x1 | 0x2 | 0x80 | 0x8 | (1ull << 63)), "WC PDE bits");
    CHECK(!(pde & (1ull << 12)) && !(pde & 0x10), "WC PDE: PAT bit and PCD clear");
    CHECK((fb_pde_value(0x480200000ull, 0) & 0x18) == 0x18, "UC PDE: PCD|PWT");

    /* window map of 1920x1080x32 at an unaligned >4 GiB base */
    uint64_t *pml4 = aligned_alloc(4096, 4096); memset(pml4, 0, 4096);
    uint64_t phys = 0x480123000ull, size = 7680ull * 1080;
    uint64_t va = fb_map_window(pml4, phys, size, 1, alloc_page);
    CHECK(va == FB_WINDOW_VA + 0x123000, "returned VA keeps the 2 MiB offset");
    CHECK(npages == 2 && (pml4[510] & 1), "PDPT+PD allocated, PML4[510] present");
    uint64_t *pdpt = (uint64_t *)(uintptr_t)(pml4[510] & 0x000FFFFFFFFFF000ull);
    uint64_t *pd = (uint64_t *)(uintptr_t)(pdpt[(FB_WINDOW_VA >> 30) & 0x1FF] & 0x000FFFFFFFFFF000ull);
    uint64_t want_pages = ((phys + size + 0x1FFFFF) / 0x200000) - phys / 0x200000;
    int ok = 1;
    for (uint64_t i = 0; i < 512; i++) {
        uint64_t e = pd[i];
        if (i < want_pages) ok &= e == fb_pde_value((phys & ~0x1FFFFFull) + i * 0x200000, 1);
        else ok &= e == 0;
    }
    CHECK(ok && want_pages == 5, "exact PD coverage, no extra 2 MiB page");
    /* second map reuses the tables */
    CHECK(fb_map_window(pml4, phys, size, 1, alloc_page) == va && npages == 2, "idempotent, no new tables");
    /* failures */
    uint64_t *p2 = aligned_alloc(4096, 4096); memset(p2, 0, 4096);
    fail_alloc_after = npages + 1;
    CHECK(fb_map_window(p2, phys, size, 1, alloc_page) == 0, "PD alloc failure -> 0");
    CHECK(fb_map_window(pml4, phys, 2ull << 30, 1, alloc_page) == 0, "> 1 GiB refused");
    CHECK(fb_map_window(pml4, 0, size, 1, alloc_page) == 0, "null phys refused");

    if (fails) { fprintf(stderr, "%d failure(s)\n", fails); return 1; }
    puts("fb hal gop slice A: ok");
    return 0;
}
