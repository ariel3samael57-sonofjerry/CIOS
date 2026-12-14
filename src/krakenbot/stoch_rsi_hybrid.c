#include <stdint.h>

double cios_stoch_rsi_hybrid(const double *rsi, int n, int p) {
    if (n < p || p < 2) return 0.0;
    double minv = rsi[n-p], maxv = rsi[n-p];
    for (int i = n-p+1; i < n; ++i) {
        if (rsi[i] < minv) minv = rsi[i];
        if (rsi[i] > maxv) maxv = rsi[i];
    }
    double range = maxv - minv;
    if (range == 0.0) return 0.5;
    return (rsi[n-1] - minv) / range;
}
