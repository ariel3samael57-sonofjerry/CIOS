#include <stdint.h>

typedef struct {
    int32_t tenkan;
    int32_t kijun;
    int32_t span_a;
    int32_t span_b;
} ichimoku_t;

static ichimoku_t ichimoku_calc(const int32_t *high, const int32_t *low, size_t len) {
    ichimoku_t r = {0};
    if (len < 9) return r;
    r.tenkan = (high[len-9] + low[len-9]) / 2;
    if (len >= 26) r.kijun = (high[len-26] + low[len-26]) / 2;
    if (len >= 52) r.span_b = (high[len-52] + low[len-52]) / 2;
    r.span_a = (r.tenkan + r.kijun) / 2;
    return r;
}
