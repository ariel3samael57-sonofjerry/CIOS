#include <stddef.h>

double profit_factor_decay(const double *factors, size_t n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (factors[i-1] > 0.0 && factors[i] > 0.0) {
            sum += (factors[i-1] - factors[i]) / factors[i-1];
        }
    }
    return sum / (n - 1);
}
