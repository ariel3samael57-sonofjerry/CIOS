#include <stdint.h>

double cios_monte_carlo_risk(const double *vol_samples, uint32_t n, uint32_t runs) {
    if (!vol_samples || n == 0 || runs == 0) return 0.0;
    double sum = 0.0;
    for (uint32_t r = 0; r < runs; r++) {
        double path = 0.0;
        for (uint32_t i = 0; i < n; i++) path += vol_samples[i];
        sum += path / n;
    }
    return sum / runs;
}
