#include <stdint.h>

void ichimoku_cloud(const double *high, const double *low, const double *close,
                    size_t n, double *tenkan, double *kijun, double *span_a,
                    double *span_b, double *chikou) {
    if (n < 52) return;
    for (size_t i = 9; i < n; ++i) {
        double max9 = high[i], min9 = low[i];
        for (size_t j = 0; j < 9 && i >= j; ++j) {
            if (high[i-j] > max9) max9 = high[i-j];
            if (low[i-j] < min9) min9 = low[i-j];
        }
        tenkan[i] = (max9 + min9) / 2.0;
    }
    /* minimal viable: tenkan only; extend in follow-up */
}
