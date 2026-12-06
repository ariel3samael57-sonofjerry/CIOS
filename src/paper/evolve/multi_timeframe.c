#include <stdint.h>

/* paper-only multi-timeframe aggregation helper */
int32_t aggregate_timeframes(const int32_t *frames, size_t n, int32_t *out) {
    if (!frames || !out || n == 0) return -1;
    int32_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        sum += frames[i];
    }
    *out = sum / (int32_t)n;
    return 0;
}
