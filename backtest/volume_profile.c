#include <stdint.h>

/* paper-only backtest node detection */
uint32_t volume_profile_node(uint64_t *vol, size_t n, uint64_t threshold) {
    uint32_t nodes = 0;
    for (size_t i = 0; i < n; i++) {
        if (vol[i] >= threshold) nodes++;
    }
    return nodes;
}
