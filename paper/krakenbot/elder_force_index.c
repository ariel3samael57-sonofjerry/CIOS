#include <stdint.h>
static inline int64_t elder_force_index(int64_t close, int64_t prev_close, int64_t vol) {
    return (close - prev_close) * vol;
}
