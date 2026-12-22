#include <stddef.h>

static double sma(const double *x, size_t n, size_t len) {
    double s = 0.0;
    for (size_t i = 0; i < len && i < n; ++i) s += x[i];
    return s / len;
}

void stoch_osc(const double *high, const double *low, const double *close,
               size_t n, int klen, int dlen, double *kout, double *dout) {
    if (!n || !klen || !dlen) return;
    for (size_t i = 0; i < n; ++i) {
        double hh = high[i], ll = low[i];
        for (int j = 1; j < klen && i >= (size_t)j; ++j) {
            if (high[i-j] > hh) hh = high[i-j];
            if (low[i-j] < ll) ll = low[i-j];
        }
        double kk = (hh == ll) ? 50.0 : 100.0 * (close[i] - ll) / (hh - ll);
        kout[i] = kk;
        if (i + 1 >= (size_t)dlen)
            dout[i] = sma(&kout[i - dlen + 1], dlen, dlen);
        else
            dout[i] = kk;
    }
}
