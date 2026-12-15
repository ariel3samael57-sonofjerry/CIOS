#include <stdint.h>

static inline double rsi_momentum(const double *prices, int len, int period) {
    if (len < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = (loss == 0.0) ? 100.0 : gain / loss;
    return 100.0 - (100.0 / (1.0 + rs));
}
