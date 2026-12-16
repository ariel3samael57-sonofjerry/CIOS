#include <stdint.h>

static int32_t fp_norm(int32_t x, int32_t y) {
    int64_t xx = (int64_t)x * x;
    int64_t yy = (int64_t)y * y;
    return (int32_t)((xx + yy) >> 16);
}

int main(void) {
    if (fp_norm(0x00010000, 0) != 0x00010000) return 1;
    if (fp_norm(0x0000ffff, 0x0000ffff) == 0) return 2;
    return 0;
}
