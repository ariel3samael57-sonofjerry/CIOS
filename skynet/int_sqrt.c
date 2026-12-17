#include <stdint.h>

uint32_t skynet_isqrt(uint32_t x) {
    uint32_t res = 0;
    uint32_t bit = 1U << 30;
    while (bit > x)
        bit >>= 2;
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
