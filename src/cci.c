#include <math.h>

/* Paper Kraken CCI - testnet only, no mainnet/keys */
double cci(const double *tp, const double *sma, const double *md, int n) {
    if (n <= 0) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += fabs(tp[i] - sma[i]);
    }
    double mean_dev = sum / n;
    if (mean_dev == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * mean_dev);
}
