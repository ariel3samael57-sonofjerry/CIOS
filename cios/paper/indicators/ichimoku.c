#include <stdint.h>

typedef struct { double tenkan, kijun, senkou_a, senkou_b, chikou; } ichimoku_t;

ichimoku_t ichimoku_compute(const double *hi, const double *lo, const double *cl, int n) {
    ichimoku_t r = {0};
    if (n > 52) {
        r.tenkan = (hi[n-1] + lo[n-9]) / 2;
        r.kijun = (hi[n-1] + lo[n-26]) / 2;
        r.senkou_a = (r.tenkan + r.kijun) / 2;
        r.senkou_b = (hi[n-1] + lo[n-52]) / 2;
        r.chikou = cl[n-1];
    }
    return r;
}
