#include <math.h>

static double downside_dev(const double *r, int n, double rf) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        double d = r[i] - rf;
        if (d < 0.0) sum += d * d;
    }
    return sqrt(sum / n);
}

double kraken_sortino(const double *returns, int n, double rf) {
    if (n <= 0) return 0.0;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += returns[i];
    mean /= n;
    double dd = downside_dev(returns, n, rf);
    return dd > 0.0 ? (mean - rf) / dd : 0.0;
}
