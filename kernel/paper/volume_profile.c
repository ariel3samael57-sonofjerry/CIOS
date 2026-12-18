#include <stdint.h>

uint64_t cios_volume_profile(uint64_t *prices, uint64_t *vols, size_t n) {
    uint64_t total = 0;
    for (size_t i = 0; i < n; i++) total += vols[i];
    return total ? total / n : 0;
}
