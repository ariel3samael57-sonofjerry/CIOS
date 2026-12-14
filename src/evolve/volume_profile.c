#include <stdint.h>

/* paper-only regime filter: volume profile node detection */
int32_t detect_vp_node(const uint32_t *vol, uint32_t len, uint32_t threshold) {
    if (!vol || len < 3) return -1;
    uint32_t peak = 0;
    uint32_t idx = 0;
    for (uint32_t i = 1; i < len-1; i++) {
        if (vol[i] > vol[i-1] && vol[i] > vol[i+1] && vol[i] >= threshold) {
            if (vol[i] > peak) { peak = vol[i]; idx = i; }
        }
    }
    return (peak > 0) ? (int32_t)idx : -1;
}
