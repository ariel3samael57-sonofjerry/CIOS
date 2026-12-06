#include <stdint.h>

int ema_ribbon_filter(const double *closes, size_t n, int tf1, int tf2, int tf3) {
    if (n < (size_t)tf3) return 0;
    double ema1 = closes[n-1], ema2 = closes[n-1], ema3 = closes[n-1];
    double a1 = 2.0 / (tf1 + 1), a2 = 2.0 / (tf2 + 1), a3 = 2.0 / (tf3 + 1);
    for (size_t i = n - tf3; i < n; ++i) {
        ema1 = a1 * closes[i] + (1 - a1) * ema1;
        ema2 = a2 * closes[i] + (1 - a2) * ema2;
        ema3 = a3 * closes[i] + (1 - a3) * ema3;
    }
    return (ema1 > ema2 && ema2 > ema3) ? 1 : 0;
}
