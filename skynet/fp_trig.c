#include <stdint.h>

/* Q16.16 fixed-point sin, small angle approx + clamp */
int32_t fp_sin(int32_t x) {
    int32_t y = x;
    if (y < 0) y = -y;
    if (y > 0x1921F) y = 0x1921F - (y - 0x1921F); /* clamp to pi/2 */
    int32_t y2 = (y * y) >> 16;
    int32_t res = y - ((y * y2) >> 18);
    return (x < 0) ? -res : res;
}
