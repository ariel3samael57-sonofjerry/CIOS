#include <stdint.h>

int stoch_xover_filter(const int16_t *k, const int16_t *d, size_t n) {
    if (n < 2) return 0;
    int16_t k0 = k[n-2], k1 = k[n-1];
    int16_t d0 = d[n-2], d1 = d[n-1];
    if (k0 < d0 && k1 > d1) return 1;
    if (k0 > d0 && k1 < d1) return -1;
    return 0;
}
