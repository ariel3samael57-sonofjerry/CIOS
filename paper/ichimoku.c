#include <stdint.h>

void ichimoku_cloud(const double *high, const double *low, const double *close,
                    double *tenkan, double *kijun, double *span_a, double *span_b,
                    size_t n, size_t p9, size_t p26, size_t p52) {
    for (size_t i = 0; i < n; i++) {
        if (i + 1 < p9) continue;
        double h9 = high[i], l9 = low[i];
        for (size_t j = 1; j < p9 && i >= j; j++) {
            if (high[i - j] > h9) h9 = high[i - j];
            if (low[i - j] < l9) l9 = low[i - j];
        }
        tenkan[i] = (h9 + l9) / 2.0;
        /* similarly for other periods; minimal stub for paper use */
    }
}
