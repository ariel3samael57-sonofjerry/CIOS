#include <stdint.h>

int64_t elders_force_index(int64_t close, int64_t prev_close, int64_t volume) {
    return (close - prev_close) * volume;
}
