#include "cios.h"

int walk_forward_backtest(const double *prices, size_t n, double threshold) {
    double mean = 0.0;
    for (size_t i = 0; i < n; i++) {
        mean = (mean * i + prices[i]) / (i + 1);
        if (prices[i] < mean - threshold) return 1; /* buy */
        if (prices[i] > mean + threshold) return -1; /* sell */
    }
    return 0;
}
