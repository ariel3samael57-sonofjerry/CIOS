#include <stdint.h>

double regime_consistency(double *r, int n, int regimes) {
    if (n < 2 || regimes < 1) return 0.0;
    double sum = 0.0;
    for (int i = 1; i < n; i++) sum += (r[i] - r[i-1]) * (i % regimes);
    return sum / n;
}
