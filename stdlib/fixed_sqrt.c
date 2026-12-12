#include <stdint.h>

/* simple fixed-point sqrt, Q16.16 in/out */
uint32_t cios_sqrt(uint32_t x) {
    uint32_t res = 0;
    uint32_t bit = 1U << 30;
    if (x == 0) return 0;
    while (bit > x) bit >>= 2;
    while (bit != 0) {
        if (x >= res + bit) {
            x -= res + bit;
            res = (res >> 1) + bit;
        } else {
            res >>= 1;
        }
        bit >>= 2;
    }
    return res;
}
