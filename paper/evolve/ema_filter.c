#include <stdint.h>

static inline double ema(double prev, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

int multi_tf_ema_filter(double *closes, size_t n, double *out, int tfs[3]) {
    if (n < 3) return 0;
    double a1 = 2.0 / (tfs[0] + 1);
    double a2 = 2.0 / (tfs[1] + 1);
    double a3 = 2.0 / (tfs[2] + 1);
    double e1 = closes[0], e2 = closes[0], e3 = closes[0];
    for (size_t i = 1; i < n; i++) {
        e1 = ema(e1, closes[i], a1);
        e2 = ema(e2, closes[i], a2);
        e3 = ema(e3, closes[i], a3);
        out[i] = (e1 > e2 && e2 > e3) ? 1 : 0;
    }
    return 1;
}
