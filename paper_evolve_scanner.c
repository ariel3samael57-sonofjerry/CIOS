#include <stdint.h>

static int detect_vp_node(uint64_t* vol, size_t n, uint64_t thresh) {
    for (size_t i = 0; i < n; i++) {
        if (vol[i] >= thresh) return (int)i;
    }
    return -1;
}
