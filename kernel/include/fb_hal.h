#pragma once
#include <stdint.h>

/* Portable framebuffer HAL — implemented per-arch or by kernel/fb.c on x86 */

struct fb_info {
    uint32_t *addr;     /* pixel base (XRGB8888) or NULL */
    uint32_t  width;
    uint32_t  height;
    uint32_t  pitch;    /* bytes per row */
    uint32_t  bpp;      /* bits per pixel */
};

/* Returns 0 if a usable framebuffer was configured */
int  arch_fb_init(void);
int  arch_fb_active(void);
void arch_fb_info(struct fb_info *out);

/* Optional soft helpers (shared) */
void fb_hal_clear(uint32_t color);
void fb_hal_fill_rect(int x, int y, int w, int h, uint32_t color);
void fb_hal_draw_string(int x, int y, const char *s, uint32_t fg, uint32_t bg);
void fb_hal_set(uint32_t *addr, uint32_t w, uint32_t h, uint32_t pitch);
