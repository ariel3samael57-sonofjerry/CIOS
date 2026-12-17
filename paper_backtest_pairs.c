#include <stdint.h>

static int32_t corr_pairs_backtest(const double *p1, const double *p2, size_t n) {
    if (!p1 || !p2 || n < 2) return -1;
    double sum = 0.0, mean1 = 0.0, mean2 = 0.0;
    for (size_t i = 0; i < n; i++) { mean1 += p1[i]; mean2 += p2[i]; }
    mean1 /= n; mean2 /= n;
    double num = 0.0, den1 = 0.0, den2 = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d1 = p1[i] - mean1, d2 = p2[i] - mean2;
        num += d1 * d2; den1 += d1 * d1; den2 += d2 * d2;
    }
    double corr = num / (den1 * den2 > 0 ? den1 * den2 : 1.0);
    return (corr > 0.7) ? 1 : 0;
}
