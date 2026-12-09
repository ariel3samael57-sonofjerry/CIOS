#include <stdint.h>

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
