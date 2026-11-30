/* CIOS Phase AC — userspace GUI via SHM client buffer (not raw FB)
 * Phase 1: 64x16 region (matches apps/manifest), stays alive as a
 * windowed app until SIGINT (the launcher kills it on window close).
 * It does NOT poll keyboard input: the PS/2 scancode queue is shared,
 * so polling would steal keys from the compositor. */
#include "libc.h"

#define SYS_SLEEP 21
/* Yield-based wait (see launcher.c): never call SYS_SLEEP. */
static void wait_ticks(long t) {
    long target = getticks() + t;
    while (getticks() < target) yield();
}

static void fill_rect_shm(int id, int x, int y, int w, int h, int stride, uint32_t color) {
    uint8_t pix[4] = {
        (uint8_t)(color & 0xff),
        (uint8_t)((color >> 8) & 0xff),
        (uint8_t)((color >> 16) & 0xff),
        (uint8_t)((color >> 24) & 0xff)
    };
    for (int row = y; row < y + h; row++) {
        for (int col = x; col < x + w; col++) {
            unsigned off = (unsigned)(row * stride + col) * 4;
            shm_write(id, off, pix, 4);
        }
    }
}

void _start(void) {
    const int W = 64, H = 16;
    long id = shm_create("win0", W, H);
    if (id < 0) {
        write(1, "guihello: shm_create failed\n", 29);
        exit(1);
    }

    /* panel */
    fill_rect_shm((int)id, 0, 0, W, H, W, 0x24283B);
    fill_rect_shm((int)id, 0, 0, W, 4, W, 0x7AA2F7);
    fill_rect_shm((int)id, 8, 7, W - 16, 3, W, 0x9ECE6A);
    fill_rect_shm((int)id, 8, 12, W - 16, 2, W, 0xE0AF68);

    damage_post(0, 0, W, H);
    /* The compositor blits our SHM region; we never blit or draw FB
     * ourselves (only the display owner may). */

    write(1, "guihello: SHM win0 drawn (phase 1)\n", 36);
    /* Stay alive as a windowed app. Exit only on SIGINT (the
     * launcher kills us when the window is closed). */
    for (;;) wait_ticks(10);
}
