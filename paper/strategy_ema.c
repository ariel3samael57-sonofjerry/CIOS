#include <stdint.h>

static inline double ema_update(double prev, double price, double alpha) {
    return prev * (1.0 - alpha) + price * alpha;
}

int ema_crossover_filter(double *closes, size_t n, int tf1, int tf2) {
    if (n < (size_t)(tf2 + 2)) return 0;
    double a1 = 2.0 / (tf1 + 1), a2 = 2.0 / (tf2 + 1);
    double e1 = closes[0], e2 = closes[0];
    for (size_t i = 1; i < n; i++) {
        e1 = ema_update(e1, closes[i], a1);
        e2 = ema_update(e2, closes[i], a2);
    }
    double e1p = ema_update(e1, closes[n-2], a1);
    double e2p = ema_update(e2, closes[n-2], a2);
    return (e1 > e2 && e1p <= e2p) ? 1 : 0;
}
