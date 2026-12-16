#include <stdint.h>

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
