#include <stdint.h>

int64_t elder_force_index(int64_t close, int64_t prev_close, uint64_t volume) {
    return (close - prev_close) * (int64_t)volume;
}
