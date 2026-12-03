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
#include <stdint.h>

void ichimoku_components(const double *high, const double *low, const double *close,
                         size_t len, double *tenkan, double *kijun,
                         double *span_a, double *span_b) {
    if (len < 52) return;
    for (size_t i = 0; i < len; ++i) {
        if (i >= 8)  *tenkan = (high[i] + low[i-8]) / 2.0;
        if (i >= 25) *kijun  = (high[i] + low[i-25]) / 2.0;
        if (i >= 25) *span_a = (*tenkan + *kijun) / 2.0;
        if (i >= 51) *span_b = (high[i] + low[i-51]) / 2.0;
    }
}
