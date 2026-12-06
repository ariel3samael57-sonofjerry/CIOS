#include <stdint.h>

/* multi-timeframe correlation filter for paper strategy selection */
int32_t cios_correlation_filter(const int32_t *tf1, const int32_t *tf2, uint32_t len) {
    if (!tf1 || !tf2 || len == 0) return 0;
    int64_t sum = 0;
    for (uint32_t i = 0; i < len; i++) {
        sum += (int64_t)tf1[i] * tf2[i];
    }
    return (int32_t)(sum / len);
}
