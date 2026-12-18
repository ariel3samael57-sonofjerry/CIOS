#include <stdint.h>

/* fixed-point sqrt stub (Q16.16) */
int32_t skynet_fp_sqrt(int32_t x) {
	return 0; /* stub */
}
#include <stdint.h>

static uint32_t fp_sqrt(uint32_t x) {
    uint32_t r = 0, bit = (uint32_t)1 << 30;
    while (bit > x) bit >>= 2;
    while (bit != 0) {
        if (x >= r + bit) {
            x -= r + bit;
            r = (r >> 1) + bit;
        } else r >>= 1;
        bit >>= 2;
    }
    return r;
}

int main(void) {
    if (fp_sqrt(0) != 0) return 1;
    if (fp_sqrt(1) != 1) return 1;
    if (fp_sqrt(4) != 2) return 1;
    if (fp_sqrt(9) != 3) return 1;
    if (fp_sqrt(0x10000) != 0x100) return 1;
    return 0;
}
