#include <stddef.h>

double contracted_walkforward_lowvol(const double *prices, size_t n, double vol_thresh) {
    if (!prices || n < 2) return 0.0;
    double sum = 0.0;
    size_t cnt = 0;
    for (size_t w = 2; w <= n; ++w) {
        double v = 0.0;
        for (size_t i = n - w; i < n; ++i) v += prices[i];
        v /= w;
        if (v < vol_thresh) {
            sum += prices[n - 1];
            ++cnt;
        }
    }
    return cnt ? sum / cnt : 0.0;
}
