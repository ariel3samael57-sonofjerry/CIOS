#include <stdint.h>

double stoch_osc_divergence(const double *price, const double *stoch, size_t n, size_t period) {
    if (n < period + 2) return 0.0;
    double ph = price[n-1], pl = price[n-2];
    double sh = stoch[n-1], sl = stoch[n-2];
    if (ph > price[n-2] && sh < stoch[n-2]) return -1.0; /* bearish */
    if (pl < price[n-2] && sl > stoch[n-2]) return 1.0;  /* bullish */
    return 0.0;
}
