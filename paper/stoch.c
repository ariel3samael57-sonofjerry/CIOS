#include <stdint.h>
static double stoch_k(double c, double h, double l, double hp, double lp) {
    if (hp == lp) return 50.0;
    return 100.0 * (c - l) / (hp - lp);
}
int walk_forward_stoch(const double *closes, const double *highs, const double *lows, size_t n, size_t period, double *out) {
    if (n < period) return -1;
    for (size_t i = period; i < n; ++i) {
        double hp = highs[i], lp = lows[i];
        for (size_t j = i - period + 1; j <= i; ++j) {
            if (highs[j] > hp) hp = highs[j];
            if (lows[j] < lp) lp = lows[j];
        }
        out[i] = stoch_k(closes[i], highs[i], lows[i], hp, lp);
    }
    return 0;
}
