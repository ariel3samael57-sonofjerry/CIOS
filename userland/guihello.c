/* CIOS Phase AC — userspace GUI via SHM client buffer (not raw FB) */
#include "libc.h"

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
    const int W = 160, H = 80;
    long id = shm_create("win0", W, H);
    if (id < 0) {
        write(1, "guihello: shm_create failed\n", 29);
        exit(1);
    }

    /* panel */
    fill_rect_shm((int)id, 0, 0, W, H, W, 0x24283B);
    fill_rect_shm((int)id, 0, 0, W, 16, W, 0x7AA2F7);
    fill_rect_shm((int)id, 8, 28, W - 16, 8, W, 0x9ECE6A);
    fill_rect_shm((int)id, 8, 48, W - 16, 8, W, 0xE0AF68);

    damage_post(0, 0, W, H);
    /* optional: if we own display, blit; compositor also attaches win0 */
    shm_blit((int)id, 40, 180);

    write(1, "guihello: SHM win0 drawn (Phase AC)\n", 36);
    exit(0);
}
