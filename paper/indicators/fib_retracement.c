#include <stdint.h>

void fib_retrace_levels(double high, double low, double *levels, int n) {
    if (high <= low || n < 1) return;
    double diff = high - low;
    static const double ratios[] = {0.236, 0.382, 0.5, 0.618, 0.786};
    int m = (n < 5) ? n : 5;
    for (int i = 0; i < m; i++) {
        levels[i] = high - diff * ratios[i];
    }
}
