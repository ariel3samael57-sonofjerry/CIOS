#include <stdint.h>

static double sar_step(double price, double sar, double af, double ep, int is_long) {
    double next = sar + af * (ep - sar);
    if (is_long) {
        if (price > ep) { ep = price; af = (af < 0.2) ? af + 0.02 : 0.2; }
        if (next > price) { is_long = 0; next = ep; af = 0.02; }
    } else {
        if (price < ep) { ep = price; af = (af < 0.2) ? af + 0.02 : 0.2; }
        if (next < price) { is_long = 1; next = ep; af = 0.02; }
    }
    return next;
}

double parabolic_sar_adaptive(const double *prices, size_t n, double *out) {
    if (n < 2) return 0.0;
    double sar = prices[0], af = 0.02, ep = prices[1];
    int is_long = prices[1] > prices[0];
    out[0] = sar;
    for (size_t i = 1; i < n; ++i) {
        sar = sar_step(prices[i], sar, af, ep, is_long);
        out[i] = sar;
    }
    return sar;
}
