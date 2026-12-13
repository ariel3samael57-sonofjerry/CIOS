#include <stddef.h>

double walkforward_entry_filter(const double *prices, size_t n, size_t window, size_t step) {
    if (!prices || n < window * 2 || step == 0) return 0.0;
    double best = 0.0;
    for (size_t start = 0; start + window * 2 <= n; start += step) {
        double insample = 0.0;
        for (size_t i = start; i < start + window; ++i) insample += prices[i];
        double oos = 0.0;
        for (size_t i = start + window; i < start + window * 2; ++i) oos += prices[i];
        if (insample > 0.0 && oos / insample > best) best = oos / insample;
    }
    return best;
}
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
