#include <stdint.h>

/* paper-only multi-timeframe aggregator */
int32_t mtf_aggregate(const int32_t *tf1, size_t n1,
                      const int32_t *tf2, size_t n2,
                      int32_t *out, size_t out_n) {
    if (!tf1 || !tf2 || !out || out_n < 1) return -1;
    size_t n = n1 < n2 ? n1 : n2;
    if (n > out_n) n = out_n;
    for (size_t i = 0; i < n; i++) out[i] = tf1[i] + tf2[i];
    return (int32_t)n;
}
