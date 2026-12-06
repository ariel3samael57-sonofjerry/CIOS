#include "include/fb_hal.h"

/* Minimal 8x8 font (ASCII 32..127) — first glyph rows only for digits/letters */
static const uint8_t font8[96][8] = {
    {0}, /* space */
    /* use sparse: generate simple block for printable */
};

static struct fb_info gfb;
static int g_active;

/* Weak defaults — arch overrides arch_fb_init */
int __attribute__((weak)) arch_fb_init(void) { return -1; }
int __attribute__((weak)) arch_fb_active(void) { return g_active && gfb.addr; }
void __attribute__((weak)) arch_fb_info(struct fb_info *out) {
    if (out) *out = gfb;
}

void fb_hal_set(uint32_t *addr, uint32_t w, uint32_t h, uint32_t pitch) {
    gfb.addr = addr;
    gfb.width = w;
    gfb.height = h;
    gfb.pitch = pitch ? pitch : w * 4;
    gfb.bpp = 32;
    g_active = addr != 0;
}

void fb_hal_clear(uint32_t color) {
    if (!g_active || !gfb.addr) return;
    for (uint32_t y = 0; y < gfb.height; y++) {
        uint32_t *row = (uint32_t *)((uint8_t *)gfb.addr + y * gfb.pitch);
        for (uint32_t x = 0; x < gfb.width; x++)
            row[x] = color;
    }
}

void fb_hal_fill_rect(int x, int y, int w, int h, uint32_t color) {
    if (!g_active || !gfb.addr) return;
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > (int)gfb.width) w = (int)gfb.width - x;
    if (y + h > (int)gfb.height) h = (int)gfb.height - y;
    if (w <= 0 || h <= 0) return;
    for (int row = 0; row < h; row++) {
        uint32_t *p = (uint32_t *)((uint8_t *)gfb.addr + (uint32_t)(y + row) * gfb.pitch) + x;
        for (int col = 0; col < w; col++)
            p[col] = color;
    }
}

void fb_hal_draw_string(int x, int y, const char *s, uint32_t fg, uint32_t bg) {
    /* Simple 8x8: filled cells for non-space chars */
    if (!g_active || !gfb.addr || !s) return;
    (void)font8;
    int cx = x;
    while (*s) {
        if (*s == '\n') { y += 10; cx = x; s++; continue; }
        fb_hal_fill_rect(cx, y, 8, 8, bg);
        if (*s != ' ')
            fb_hal_fill_rect(cx + 1, y + 1, 6, 6, fg);
        cx += 8;
        s++;
    }
}

/* ---- DRIVERS D10 slice A (job #2501): GOP mode capture + WC mapping ----
 * Design: docs/os/drivers-d10-gop-framebuffer.md. Pure logic first (tested
 * on the host by tests/fb-hal-gop.sh); the x86 MSR/CPUID part is guarded. */

struct mb2_fb_tag_raw {
    uint32_t type, size;
    uint64_t addr;
    uint32_t pitch, width, height;
    uint8_t  bpp, fb_type;
    uint16_t reserved;
    uint8_t  r_pos, r_size, g_pos, g_size, b_pos, b_size;
} __attribute__((packed));

int fb_mode_from_mb2_tag(const void *tag, uint32_t tag_size, struct fb_mode *m) {
    if (!tag || !m || tag_size < sizeof(struct mb2_fb_tag_raw)) return -1;
    const struct mb2_fb_tag_raw *t = (const struct mb2_fb_tag_raw *)tag;
    if (t->type != 8) return -1;
    if (t->fb_type != 1) return -2;                  /* indexed / EGA text */
    if (t->bpp != 16 && t->bpp != 24 && t->bpp != 32) return -3;
    if (!t->addr || !t->width || !t->height) return -4;
    uint64_t row = (uint64_t)t->width * (t->bpp / 8u);
    if (t->pitch < row) return -5;
    if ((uint64_t)t->pitch * t->height > (1ull << 30)) return -6;
    if (t->r_size > 8 || t->g_size > 8 || t->b_size > 8 ||
        t->r_pos + t->r_size > t->bpp || t->g_pos + t->g_size > t->bpp ||
        t->b_pos + t->b_size > t->bpp) return -7;
    m->phys = t->addr;
    m->width = t->width; m->height = t->height;
    m->pitch = t->pitch; m->bpp = t->bpp;
    m->r_pos = t->r_pos; m->r_size = t->r_size;
    m->g_pos = t->g_pos; m->g_size = t->g_size;
    m->b_pos = t->b_pos; m->b_size = t->b_size;
    m->type = t->fb_type;
    return 0;
}

uint64_t fb_pat_with_wc(uint64_t cur) {
    return (cur & ~(0xFFull << 8)) | (0x01ull << 8);
}

uint64_t fb_pde_value(uint64_t phys_2m, int wc) {
    uint64_t v = (phys_2m & 0x000FFFFFFFE00000ull) | FB_PDE_P | FB_PDE_W | FB_PDE_PS | FB_PDE_NX;
    return v | (wc ? FB_PDE_PWT : (FB_PDE_PCD | FB_PDE_PWT));
}

#define FB_TBL_ADDR(e) ((uint64_t *)(uintptr_t)((e) & 0x000FFFFFFFFFF000ull))

static uint64_t *fb_next_table(uint64_t *tbl, unsigned idx, void *(*alloc_page)(void)) {
    if (tbl[idx] & FB_PDE_P) {
        if (tbl[idx] & FB_PDE_PS) return 0;          /* huge page already there */
        return FB_TBL_ADDR(tbl[idx]);
    }
    uint64_t *n = (uint64_t *)alloc_page();
    if (!n || ((uintptr_t)n & 0xFFF)) return 0;
    tbl[idx] = (uint64_t)(uintptr_t)n | FB_PDE_P | FB_PDE_W;
    return n;
}

uint64_t fb_map_window(uint64_t *pml4, uint64_t phys, uint64_t size, int wc,
                       void *(*alloc_page)(void)) {
    if (!pml4 || !phys || !size || !alloc_page) return 0;
    const uint64_t two_m = 1ull << 21;
    uint64_t start = phys & ~(two_m - 1);
    uint64_t end = (phys + size + two_m - 1) & ~(two_m - 1);
    uint64_t pages = (end - start) / two_m;
    if (pages > 512) return 0;                       /* window = one PD (1 GiB) */

    unsigned l4 = (unsigned)((FB_WINDOW_VA >> 39) & 0x1FF);
    unsigned l3 = (unsigned)((FB_WINDOW_VA >> 30) & 0x1FF);
    uint64_t *pdpt = fb_next_table(pml4, l4, alloc_page);
    if (!pdpt) return 0;
    uint64_t *pd = fb_next_table(pdpt, l3, alloc_page);
    if (!pd) return 0;
    for (uint64_t i = 0; i < pages; i++)
        pd[i] = fb_pde_value(start + i * two_m, wc);
    return FB_WINDOW_VA + (phys - start);
}

#if defined(__x86_64__) || defined(__amd64__)
int fb_enable_pat_wc(void) {
    uint32_t a, b, c, d;
    __asm__ volatile ("cpuid" : "=a"(a), "=b"(b), "=c"(c), "=d"(d) : "a"(1), "c"(0));
    (void)a; (void)b; (void)c;
    if (!(d & (1u << 16))) return 0;                 /* no PAT: stay UC */
    uint32_t lo, hi;
    __asm__ volatile ("rdmsr" : "=a"(lo), "=d"(hi) : "c"(0x277));
    uint64_t pat = fb_pat_with_wc(((uint64_t)hi << 32) | lo);
    __asm__ volatile ("wrmsr" :: "c"(0x277), "a"((uint32_t)pat), "d"((uint32_t)(pat >> 32)));
    return 1;
}
#else
int fb_enable_pat_wc(void) { return 0; }
#endif


int fb_hal_fallback_mode(struct fb_mode *m) {
    if (!m) return -1;
    m->phys = 0xFD000000;
    m->width = 1024; m->height = 768;
    m->pitch = 4096; m->bpp = 32;
    m->r_pos = 16; m->r_size = 8;
    m->g_pos = 8; m->g_size = 8;
    m->b_pos = 0; m->b_size = 8;
    m->type = 1;
    return 0;
}

void fb_hal_blit(uint32_t x, uint32_t y, uint32_t w, uint32_t h, const uint32_t *src) {
    if (!g_active || !gfb.addr || !src) return;
    for (uint32_t row = 0; row < h; row++) {
        uint32_t *dst = (uint32_t *)((uint8_t *)gfb.addr + (y + row) * gfb.pitch) + x;
        for (uint32_t col = 0; col < w; col++) dst[col] = src[row * w + col];
    }
}
