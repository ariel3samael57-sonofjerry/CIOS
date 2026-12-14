#include <stddef.h>

static double stoch_osc(double close, double low14, double high14) {
    if (high14 == low14) return 50.0;
    return 100.0 * (close - low14) / (high14 - low14);
}

double fitness_stoch_osc_crossover(const double *closes, const double *lows, const double *highs, size_t n) {
    if (n < 2) return 0.0;
    double k_prev = stoch_osc(closes[n-2], lows[n-2], highs[n-2]);
    double k_now = stoch_osc(closes[n-1], lows[n-1], highs[n-1]);
    if ((k_prev < 20.0 && k_now > 20.0) || (k_prev > 80.0 && k_now < 80.0)) return 1.0;
    return 0.0;
}
#include <stdint.h>

/* paper krakenbot fitness: stochastic oscillator */
static inline uint32_t stoch_osc(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high == low || period == 0) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    if (k > 100) k = 100;
    return k;
}

uint32_t fitness_stoch(uint32_t *closes, uint32_t *lows, uint32_t *highs, uint32_t n) {
    if (n < 14) return 0;
    uint32_t sum = 0;
    for (uint32_t i = n - 14; i < n; i++) {
        sum += stoch_osc(closes[i], lows[i], highs[i], 14);
    }
    return sum / 14;
}
