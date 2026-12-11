#include <stddef.h>

double equity_smoothness_penalty(const double *curve, size_t n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double d = curve[i] - curve[i-1];
        sum += d * d;
    }
    return sum / (n - 1);
}
