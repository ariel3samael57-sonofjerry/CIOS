#include <stdint.h>

static inline double ema(double prev, double price, double alpha) {
    return prev * (1.0 - alpha) + price * alpha;
}

int multi_tf_ema_xover(const double *closes, size_t n,
                       double tf1_alpha, double tf2_alpha,
                       double *out_sig) {
    if (n < 2) return 0;
    double e1 = closes[0], e2 = closes[0];
    for (size_t i = 1; i < n; ++i) {
        e1 = ema(e1, closes[i], tf1_alpha);
        e2 = ema(e2, closes[i], tf2_alpha);
    }
    *out_sig = (e1 > e2) ? 1.0 : (e1 < e2) ? -1.0 : 0.0;
    return 1;
}
