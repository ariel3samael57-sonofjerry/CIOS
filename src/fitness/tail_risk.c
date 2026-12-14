#include <stddef.h>

double tail_risk_penalty(const double *returns, size_t n, double threshold) {
    if (!returns || n == 0) return 0.0;
    double sum = 0.0;
    size_t count = 0;
    for (size_t i = 0; i < n; ++i) {
        if (returns[i] < threshold) {
            sum += threshold - returns[i];
            ++count;
        }
    }
    return count ? sum / count : 0.0;
}
