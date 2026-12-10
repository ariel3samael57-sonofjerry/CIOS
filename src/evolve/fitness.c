#include <math.h>

double sharpe_sortino(double *rets, size_t n, double rf) {
    if (n < 2) return 0.0;
    double sum = 0.0, sum2 = 0.0, dsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double r = rets[i] - rf;
        sum += r;
        sum2 += r * r;
        if (r < 0) dsum += r * r;
    }
    double mean = sum / n;
    double var = sum2 / n - mean * mean;
    double vol = var > 0 ? sqrt(var) : 1.0;
    double dvol = dsum / n > 0 ? sqrt(dsum / n) : 1.0;
    double sharpe = mean / vol;
    double sortino = mean / dvol;
    return 0.5 * (sharpe + sortino);
}

double fitness(double ret[], int n, double max_dd) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += ret[i];
    double pen = max_dd > 0.0 ? max_dd * 0.5 : 0.0;
    return sum - pen;
}
