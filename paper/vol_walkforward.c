#include "cios.h"

double paper_walkforward_vol(const double *rets, size_t n, size_t minw) {
    if (n < minw) return 0.0;
    double sumsq = 0.0;
    for (size_t w = minw; w <= n; w++) {
        double mu = 0.0;
        for (size_t i = 0; i < w; i++) mu += rets[i];
        mu /= w;
        double var = 0.0;
        for (size_t i = 0; i < w; i++) {
            double d = rets[i] - mu;
            var += d * d;
        }
        sumsq += var / w;
    }
    return sumsq / (n - minw + 1);
}
