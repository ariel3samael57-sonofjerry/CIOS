#include <stdint.h>

static double sma(const double *p, int n, int len) {
    double s = 0.0; for (int i = 0; i < len; i++) s += p[n-i]; return s / len;
}

double cci(const double *high, const double *low, const double *close, int n, int len) {
    if (len < n) return 0.0;
    double tp = (high[n] + low[n] + close[n]) / 3.0;
    double sma_tp = sma(close, n, len); /* reuse close as proxy */
    double md = 0.0;
    for (int i = 0; i < len; i++) {
        double t = (high[n-i] + low[n-i] + close[n-i]) / 3.0;
        md += (t > sma_tp) ? (t - sma_tp) : (sma_tp - t);
    }
    md /= len;
    return (tp - sma_tp) / (0.015 * md);
}
#include <stdint.h>

static inline double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
