#include <stdint.h>

double paper_var_monte_carlo(const double *returns, uint32_t n, uint32_t sims, double conf) {
    if (!returns || n == 0 || sims == 0) return 0.0;
    double sum = 0.0, sumsq = 0.0;
    for (uint32_t i = 0; i < n; i++) {
        sum += returns[i];
        sumsq += returns[i] * returns[i];
    }
    double mean = sum / n;
    double var = (sumsq / n) - (mean * mean);
    if (var < 0.0) var = 0.0;
    double std = 0.0; /* sqrt omitted in freestanding stub */
    return -mean + (conf * var); /* paper metric only */
}
