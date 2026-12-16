#include <stdint.h>

int volume_profile_node(double *vol, size_t n, double threshold) {
    if (!vol || n < 2) return -1;
    double peak = 0.0;
    size_t idx = 0;
    for (size_t i = 0; i < n; i++) {
        if (vol[i] > peak) {
            peak = vol[i];
            idx = i;
        }
    }
    return (peak >= threshold) ? (int)idx : -1;
}
uint32_t detect_volume_profile_node(const uint32_t *vol, uint32_t n) {
    uint32_t maxv = 0, node = 0;
    for (uint32_t i = 0; i < n; i++) {
        if (vol[i] > maxv) {
            maxv = vol[i];
            node = i;
        }
    }
    return node;
}
