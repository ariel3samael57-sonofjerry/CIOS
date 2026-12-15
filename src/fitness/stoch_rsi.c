#include <stdint.h>

/* paper-only stochastic RSI for evolve fitness */
double stoch_rsi(const double *rsi, int n, int k) {
    if (n < k || k < 2) return 0.0;
    double minv = rsi[n-k], maxv = rsi[n-k];
    for (int i = n-k+1; i < n; ++i) {
        if (rsi[i] < minv) minv = rsi[i];
        if (rsi[i] > maxv) maxv = rsi[i];
    }
    double range = maxv - minv;
    return range > 0.0 ? (rsi[n-1] - minv) / range : 0.0;
}
