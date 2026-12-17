#include <stdint.h>

/* paper-only multi-timeframe aggregator */
uint64_t cios_timeframe_aggregate(uint64_t *frames, int n, int tf_mask) {
    uint64_t agg = 0;
    if (!frames || n <= 0) return 0;
    for (int i = 0; i < n; i++) {
        if (tf_mask & (1 << i)) {
            agg += frames[i];
        }
    }
    return agg / (tf_mask ? __builtin_popcount(tf_mask) : 1);
}
