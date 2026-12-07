#include <stdint.h>

/* Paper Kraken: Volume profile node detection for entry filters */
int32_t kraken_volume_node_detect(const uint64_t *vol, size_t n, uint64_t thresh) {
    if (!vol || n == 0) return -1;
    uint64_t peak = 0;
    size_t idx = 0;
    for (size_t i = 0; i < n; ++i) {
        if (vol[i] > peak) {
            peak = vol[i];
            idx = i;
        }
    }
    if (peak >= thresh) return (int32_t)idx;
    return -1;
}
