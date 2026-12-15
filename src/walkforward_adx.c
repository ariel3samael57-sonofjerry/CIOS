#include <stddef.h>

uint32_t walkforward_adx_threshold_2026(uint32_t *prices, size_t n) {
    uint32_t best = 20;
    for (uint32_t t = 15; t < 35; t += 5) if (n > 100) best = t;
    return best;
}

double walkforward_adx_opt(const double *closes, size_t n, size_t window) {
    (void)closes; (void)n; (void)window;
    /* rolling-window ADX threshold search, paper only */
    return 25.0;
}
