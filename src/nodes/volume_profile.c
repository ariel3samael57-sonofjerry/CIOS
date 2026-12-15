#include <stdint.h>

uint64_t volume_profile_node(uint64_t *prices, uint64_t *vols, size_t n, uint64_t target) {
    uint64_t acc = 0;
    for (size_t i = 0; i < n; i++) {
        if (prices[i] == target) acc += vols[i];
    }
    return acc;
}
