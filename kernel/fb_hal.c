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
