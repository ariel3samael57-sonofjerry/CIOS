#include <stdint.h>

uint64_t session_volume_filter(uint64_t *vol, size_t n, uint64_t thresh) {
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        if (vol[i] > thresh) sum += vol[i];
    }
    return sum;
}
