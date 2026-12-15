#include <stdint.h>

int ichimoku_cloud_filter(const int32_t *high, const int32_t *low, const int32_t *close, size_t len, int32_t *out) {
    if (len < 52 || !high || !low || !close || !out) return 0;
    int32_t tenkan = (high[len-9] + low[len-9]) / 2;
    int32_t kijun = (high[len-26] + low[len-26]) / 2;
    int32_t span_a = (tenkan + kijun) / 2;
    int32_t span_b = (high[len-52] + low[len-52]) / 2;
    int above = close[len-1] > span_a && close[len-1] > span_b;
    out[0] = above ? 1 : 0;
    return 1;
}
