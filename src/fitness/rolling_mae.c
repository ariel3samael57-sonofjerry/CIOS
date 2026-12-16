#include <stdint.h>

/* rolling max adverse excursion for paper backtest fitness */
double cios_rolling_mae(const double *equity, size_t n, size_t window) {
    if (!equity || n == 0 || window == 0) return 0.0;
    double mae = 0.0;
    for (size_t i = window; i <= n; ++i) {
        double peak = equity[i - window];
        for (size_t j = i - window + 1; j < i; ++j) {
            if (equity[j] > peak) peak = equity[j];
        }
        double exc = peak - equity[i - 1];
        if (exc > mae) mae = exc;
    }
    return mae;
}
