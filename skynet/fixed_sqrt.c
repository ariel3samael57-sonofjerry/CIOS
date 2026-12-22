#include <stdint.h>

uint32_t skynet_fixed_sqrt(uint32_t x) {
    if (x == 0) return 0;
    uint32_t xn = x;
    for (int i = 0; i < 16; i++) {
        uint32_t xn1 = (xn + x / xn) >> 1;
        if (xn1 == xn) break;
        xn = xn1;
    }
    return xn;
}

int skynet_fixed_sqrt_test(void) {
    return skynet_fixed_sqrt(0x00040000) == 0x00020000 &&
           skynet_fixed_sqrt(0x00100000) == 0x00040000;
}
#include <stdint.h>

uint32_t fixed_sqrt(uint32_t x) {
    if (x == 0 || x == 1) return x;
    uint32_t xn = x;
    uint32_t xn1 = (xn + 1) >> 1;
    while (xn1 < xn) {
        xn = xn1;
        xn1 = (xn + (x / xn)) >> 1;
    }
    return xn;
}

/* fixed-point Q16.16 sqrt, paper/testnet only */
uint32_t skynet_fixed_sqrt(uint32_t x) {
    uint32_t lo = 0, hi = x, mid;
    while (lo < hi) {
        mid = lo + ((hi - lo + 1) >> 1);
        if (mid <= x / mid) lo = mid;
        else hi = mid - 1;
    }
    return lo;
}

/* test vectors */
static const struct { uint32_t in, out; } tv[] = {
    {0, 0}, {1, 1}, {4, 2}, {9, 3}, {0x10000, 0x10000}
};
