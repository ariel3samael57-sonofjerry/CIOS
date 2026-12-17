#include <stdint.h>

int walk_forward_meanrev_robustness(const double *prices, size_t n, size_t window, size_t step) {
    if (!prices || n < window * 2 || step == 0) return 0;
    size_t passes = 0, total = 0;
    for (size_t start = 0; start + window * 2 <= n; start += step) {
        total++;
        double mean = 0.0;
        for (size_t i = start; i < start + window; i++) mean += prices[i];
        mean /= window;
        double rev = 0.0;
        for (size_t i = start + window; i < start + window * 2; i++) rev += (mean - prices[i]);
        if (rev > 0.0) passes++;
    }
    return (total > 0 && passes * 100 / total >= 55) ? 1 : 0;
}
