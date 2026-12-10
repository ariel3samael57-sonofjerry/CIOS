#include <stddef.h>

double cios_fitness_trade_duration(const unsigned *durs, size_t n) {
    if (!durs || n == 0) return 0.0;
    unsigned long sum = 0;
    for (size_t i = 0; i < n; i++) sum += durs[i];
    double mean = (double)sum / n;
    double penalty = 0.0;
    for (size_t i = 0; i < n; i++) {
        double dev = durs[i] - mean;
        penalty += dev * dev;
    }
    return mean > 0.0 ? (mean / (1.0 + penalty / n)) : 0.0;
}
