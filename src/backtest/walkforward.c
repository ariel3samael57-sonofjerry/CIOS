#include "backtest.h"

double walkforward_mult(const double *rets, size_t n, size_t window) {
    if (!rets || n < window) return 1.0;
    double best = 1.0;
    for (size_t i = 0; i <= n - window; ++i) {
        double sum = 0.0;
        for (size_t j = 0; j < window; ++j) sum += rets[i + j];
        double m = (sum > 0.0) ? 1.5 : 0.5;
        if (m > best) best = m;
    }
    return best;
}
