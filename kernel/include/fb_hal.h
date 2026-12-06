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

/* ---- DRIVERS D10 slice A (job #2501): GOP mode capture + WC mapping ---- */

/* Pixel format and geometry captured from the boot framebuffer tag
 * (multiboot2 type 8, which GRUB/Limine fill from UEFI GOP). */
struct fb_mode {
    uint64_t phys;      /* framebuffer physical base (may be above 4 GiB) */
    uint32_t width, height, pitch, bpp;
    uint8_t  r_pos, r_size, g_pos, g_size, b_pos, b_size;
    uint8_t  type;      /* 1 = direct RGB */
};

/* Parse one multiboot2 framebuffer tag. Returns 0 and fills *m when the mode
 * is a usable direct-RGB mode (16/24/32 bpp, pitch >= width*bytes, non-zero
 * base, size fits in 1 GiB); otherwise a negative code. */
int fb_mode_from_mb2_tag(const void *tag, uint32_t tag_size, struct fb_mode *m);

/* IA32_PAT value with entry 1 set to write-combining (0x01); other entries
 * keep `cur`. Selected by PWT=1, PCD=0, PAT=0 in a PDE/PTE. */
uint64_t fb_pat_with_wc(uint64_t cur);

#define FB_PDE_P    (1ull << 0)
#define FB_PDE_W    (1ull << 1)
#define FB_PDE_PWT  (1ull << 3)
#define FB_PDE_PCD  (1ull << 4)
#define FB_PDE_PS   (1ull << 7)
#define FB_PDE_NX   (1ull << 63)
#define FB_WINDOW_VA 0xFFFFFF0000000000ull   /* PML4 slot 510 */

/* PDE value for one 2 MiB framebuffer page. wc=1 selects PAT entry 1 (WC,
 * after fb_pat_with_wc is programmed); wc=0 gives UC (PCD|PWT). */
uint64_t fb_pde_value(uint64_t phys_2m, int wc);

/* Map [phys, phys+size) at FB_WINDOW_VA + (phys & 0x1FFFFF) with 2 MiB pages
 * in the 4-level table rooted at pml4 (physical == virtual for table pages).
 * alloc_page must return a zeroed, 4 KiB-aligned page or NULL. Returns the
 * virtual address of `phys`, or 0 on failure (nothing is left half-mapped in
 * the PD: the window PD is filled only after all tables exist). */
uint64_t fb_map_window(uint64_t *pml4, uint64_t phys, uint64_t size, int wc,
                       void *(*alloc_page)(void));

/* x86_64 only: 1 if CPUID reports PAT, and programs entry 1 = WC. */
int fb_enable_pat_wc(void);
