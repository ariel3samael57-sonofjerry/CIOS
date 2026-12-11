#include <stdint.h>

static inline double stoch_k(uint64_t close, uint64_t high_n, uint64_t low_n) {
    if (high_n == low_n) return 50.0;
    return 100.0 * (close - low_n) / (high_n - low_n);
}

double evolve_fitness_stoch_xover(uint64_t closes[], uint64_t highs[], uint64_t lows[], size_t n) {
    if (n < 14) return 0.0;
    double k_prev = stoch_k(closes[n-2], highs[n-2], lows[n-2]);
    double k = stoch_k(closes[n-1], highs[n-1], lows[n-1]);
    if (k_prev < 20.0 && k > 20.0) return 1.0;
    if (k_prev > 80.0 && k < 80.0) return -1.0;
    return 0.0;
}
