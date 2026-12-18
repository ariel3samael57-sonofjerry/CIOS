#include <stdint.h>

double kraken_fitness(const double *rets, size_t n, double max_dd) {
    if (!rets || n == 0) return 0.0;
    double sum = 0.0, peak = 0.0, dd = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum += rets[i];
        peak = (peak > sum) ? peak : sum;
        double cur = peak - sum;
        dd = (dd > cur) ? dd : cur;
    }
    double fit = sum / n;
    if (max_dd > 0.0) fit -= (dd / max_dd) * 0.5;
    return fit;
}

double kraken_fitness(double ret, double dd, double vol) {
    if (dd < 0.0) dd = 0.0;
    double pen = 1.5 * dd + 0.3 * vol;
    return ret - pen;
}

double kraken_fitness(double pf, double rf) {
    if (pf <= 0.0 || rf <= 0.0) return 0.0;
    return pf * rf;
}
double kraken_fitness_weight(double base, unsigned trades) {
    if (trades > 100) return base * 0.7;
    if (trades > 20) return base * 0.85;
    return base;
}
