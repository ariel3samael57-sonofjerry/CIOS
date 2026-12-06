/* Host test for kernel/fb.c pixel addressing (DRIVERS D10 P0).
 * fb_put_pixel used to add y*pitch + x*4 to a uint32_t pointer, scaling the
 * offset by 4 and writing past the framebuffer for any y > 0. */
#include "../kernel/include/kernel.h"

void *malloc(unsigned long);
void *memset(void *, int, unsigned long);
int printf(const char *, ...);

uint64_t pml4_boot[512], pdpt_boot[512], pd_boot[512];
void console_write(const char *s) { (void)s; }
void console_write_hex(uint64_t v) { (void)v; }
void console_write_dec(uint64_t v) { (void)v; }

#define W 40u
#define H 30u
#define PITCH (W * 4u + 64u) /* padded pitch, like real GOP modes */
#define GUARD 4096u

int main(void) {
    unsigned long bytes = (unsigned long)PITCH * H + 2 * GUARD;
    uint8_t *mem = malloc(bytes);
    if (!mem) return 2;
    memset(mem, 0xAB, bytes);
    uint8_t *vram = mem + GUARD;

    /* minimal multiboot2 info: 8-byte header, fb tag (type 8), end tag */
    uint32_t mb[16];
    memset(mb, 0, sizeof mb);
    uint8_t *tag = (uint8_t *)mb + 8;
    *(uint32_t *)(tag + 0) = 8;               /* type */
    *(uint32_t *)(tag + 4) = 32;              /* size (padded to 8) */
    *(uint64_t *)(tag + 8) = (uint64_t)(uintptr_t)vram;
    *(uint32_t *)(tag + 16) = PITCH;
    *(uint32_t *)(tag + 20) = W;
    *(uint32_t *)(tag + 24) = H;
    *(uint8_t *)(tag + 28) = 32;              /* bpp */
    fb_init((uint64_t)(uintptr_t)mb);
    if (!fb_active()) { printf("fb not active\n"); return 1; }
    fb_clear(0);

    int fails = 0;
    for (uint32_t y = 0; y < H; y += 7) {
        for (uint32_t x = 0; x < W; x += 9) {
            uint32_t c = 0x00100000u | (y << 8) | x;
            fb_put_pixel((int)x, (int)y, c);
            uint32_t *want = (uint32_t *)(vram + y * PITCH) + x;
            if (*want != c || fb_get_pixel((int)x, (int)y) != c) {
                printf("pixel (%u,%u) not at y*pitch+4x\n", x, y);
                fails++;
            }
        }
    }
    fb_put_pixel((int)W - 1, (int)H - 1, 0x00ABCDEFu);
    if (fb_get_pixel((int)W - 1, (int)H - 1) != 0x00ABCDEFu) { printf("last pixel wrong\n"); fails++; }
    /* clipped writes must not touch memory */
    fb_put_pixel(-1, 0, 1); fb_put_pixel(0, -1, 1);
    fb_put_pixel((int)W, 0, 1); fb_put_pixel(0, (int)H, 1);
    for (unsigned long i = 0; i < GUARD; i++) {
        if (mem[i] != 0xAB || mem[GUARD + (unsigned long)PITCH * H + i] != 0xAB) {
            printf("write outside framebuffer at guard offset %lu\n", i);
            fails++;
            break;
        }
    }
    if (fails) { printf("%d failure(s)\n", fails); return 1; }
    printf("fb put_pixel addressing: ok\n");
    return 0;
}
