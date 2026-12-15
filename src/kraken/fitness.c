#include <stdint.h>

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
