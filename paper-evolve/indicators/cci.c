#include <stdint.h>

static inline double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *high, const double *low, const double *close, int n, int i) {
    if (i < n - 1) return 0.0;
    double sum = 0.0, sumd = 0.0;
    for (int j = i - n + 1; j <= i; j++) {
        double t = tp(high[j], low[j], close[j]);
        sum += t;
    }
    double sma = sum / n;
    for (int j = i - n + 1; j <= i; j++) {
        double t = tp(high[j], low[j], close[j]);
        sumd += (t > sma ? t - sma : sma - t);
    }
    double md = sumd / n;
    return (tp(high[i], low[i], close[i]) - sma) / (0.015 * md);
}
