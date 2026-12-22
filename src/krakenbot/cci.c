#include <stdint.h>

static inline double tp(double h, double l, double c) {
    return (h + l + c) / 3.0;
}

double cci(double *high, double *low, double *close, int n, int idx) {
    if (idx < n) return 0.0;
    double sum = 0.0, sumd = 0.0;
    for (int i = idx - n + 1; i <= idx; i++) {
        double t = tp(high[i], low[i], close[i]);
        sum += t;
    }
    double sma = sum / n;
    for (int i = idx - n + 1; i <= idx; i++) {
        double t = tp(high[i], low[i], close[i]);
        sumd += (t > sma ? t - sma : sma - t);
    }
    double md = sumd / n;
    return (tp(high[idx], low[idx], close[idx]) - sma) / (0.015 * md);
}
