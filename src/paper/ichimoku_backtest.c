#include <stdint.h>

typedef struct {
    int64_t tenkan;
    int64_t kijun;
    int64_t senkou_a;
    int64_t senkou_b;
} ichimoku_t;

static ichimoku_t ichimoku_compute(const int64_t *closes, size_t n) {
    ichimoku_t r = {0};
    if (n >= 9) r.tenkan = (closes[n-9] + closes[n-1]) / 2;
    if (n >= 26) r.kijun = (closes[n-26] + closes[n-1]) / 2;
    if (n >= 26) {
        r.senkou_a = (r.tenkan + r.kijun) / 2;
        r.senkou_b = (closes[n-52] + closes[n-27]) / 2;
    }
    return r;
}
