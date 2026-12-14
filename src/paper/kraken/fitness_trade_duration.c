#include <stddef.h>

double fitness_trade_duration(const double *durs, size_t n) {
    if (n < 2) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (size_t i = 0; i < n; i++) { sum += durs[i]; sum2 += durs[i]*durs[i]; }
    double mean = sum / n;
    double var = (sum2 / n) - (mean * mean);
    return var > 0.0 ? 1.0 / (1.0 + var) : 0.0;
}
