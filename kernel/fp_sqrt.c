#include <stdint.h>

uint32_t fp_sqrt(uint32_t x) {
    if (x == 0 || x == 1) return x;
    uint32_t y = x;
    uint32_t z = (x + 1) >> 1;
    while (z < y) {
        y = z;
        z = (z + x / z) >> 1;
    }
    return y;
}
