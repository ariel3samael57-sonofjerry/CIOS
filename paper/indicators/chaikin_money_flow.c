#include <stdint.h>

double cmf(const double *high, const double *low, const double *close,
           const double *volume, size_t n, size_t len) {
    if (n == 0 || len < n) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (size_t i = len - n; i < len; ++i) {
        double h = high[i], l = low[i], c = close[i], v = volume[i];
        double mfm = (h == l) ? 0.0 : (((c - l) - (h - c)) / (h - l));
        sum_mfv += mfm * v;
        sum_vol += v;
    }
    return (sum_vol == 0.0) ? 0.0 : (sum_mfv / sum_vol);
}
