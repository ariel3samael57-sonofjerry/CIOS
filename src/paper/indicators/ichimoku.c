#include <stdint.h>
void ichimoku_tenkan(void) {}
void ichimoku_kijun(void) {}
void ichimoku_senkou_a(void) {}
void ichimoku_senkou_b(void) {}
void ichimoku_chikou(void) {}

typedef struct {
    int32_t tenkan;
    int32_t kijun;
    int32_t span_a;
    int32_t span_b;
} ichimoku_t;

static ichimoku_t ichimoku_calc(const int32_t *high, const int32_t *low, size_t n) {
    ichimoku_t r = {0};
    if (n >= 9) r.tenkan = (high[n-9] + low[n-9]) / 2;
    if (n >= 26) r.kijun = (high[n-26] + low[n-26]) / 2;
    if (n >= 26) r.span_a = (r.tenkan + r.kijun) / 2;
    if (n >= 52) r.span_b = (high[n-52] + low[n-52]) / 2;
    return r;
}
