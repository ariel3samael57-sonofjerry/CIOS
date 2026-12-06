#include <stdint.h>

/* paper-only stochastic crossover filter */
double stoch_filter(double close, double low_n, double high_n, double d) {
    if (high_n == low_n) return 0.0;
    double k = 100.0 * (close - low_n) / (high_n - low_n);
    if (k > d) return 1.0;
    if (k < d) return -1.0;
    return 0.0;
}
