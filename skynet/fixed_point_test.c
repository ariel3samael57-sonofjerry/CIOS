#include <stdint.h>

static int32_t fp_mul(int32_t a, int32_t b, int shift) {
    return (int32_t)(((int64_t)a * b) >> shift);
}

int fixed_point_test(void) {
    int32_t r = fp_mul(0x10000, 0x20000, 16);
    return r == 0x20000 ? 0 : -1;
}
