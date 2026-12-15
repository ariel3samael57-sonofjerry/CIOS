#include <math.h>

double equity_smoothness(const double *curve, int n) {
    if (n < 2) return 0.0;
    double sum = 0.0, sumsq = 0.0;
    for (int i = 1; i < n; i++) {
        double r = curve[i] - curve[i-1];
        sum += r;
        sumsq += r * r;
    }
    double mean = sum / (n - 1);
    double var = (sumsq / (n - 1)) - (mean * mean);
    return var > 0.0 ? sqrt(var) : 0.0;
}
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
