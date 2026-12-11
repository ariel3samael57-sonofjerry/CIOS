#include <stdint.h>

/* paper-only stochastic oscillator filter for strategy evolve */
double stoch_filter(double close, double low, double high, uint32_t period) {
    if (period == 0 || high <= low) return 0.0;
    double k = 100.0 * (close - low) / (high - low);
    if (k < 0.0) k = 0.0;
    if (k > 100.0) k = 100.0;
    return k;
}
