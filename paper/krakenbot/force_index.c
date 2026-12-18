#include <stdint.h>

static inline int64_t force_index(int64_t close, int64_t prev_close, uint64_t volume) {
    int64_t delta = close - prev_close;
    return delta * (int64_t)volume;
}

int64_t force_index_vw(int64_t close, int64_t prev_close, uint64_t volume, uint64_t vol_weight) {
    return force_index(close, prev_close, volume) * (int64_t)vol_weight;
}
