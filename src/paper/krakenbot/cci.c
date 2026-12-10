#include <math.h>

double cci(const double *tp, int n, int p) {
    if (n < p) return 0.0;
    double sum = 0.0;
    for (int i = n - p; i < n; i++) sum += tp[i];
    double sma = sum / p;
    double md = 0.0;
    for (int i = n - p; i < n; i++) md += fabs(tp[i] - sma);
    md /= p;
    return (tp[n-1] - sma) / (0.015 * md);
}
#include <math.h>
#include "cci.h"

long cci_compute(const double *high, const double *low, const double *close,
                 size_t n, int period, double *out) {
    if (!high || !low || !close || !out || period < 2 || n < (size_t)period)
        return -1;
    size_t p = (size_t)period;
    for (size_t i = 0; i < n; i++) {
        out[i] = 0.0;
        if (i + 1 < p) continue;
        double sum = 0.0;
        for (size_t k = i + 1 - p; k <= i; k++)
            sum += (high[k] + low[k] + close[k]) / 3.0;
        double sma = sum / (double)p;
        double dev = 0.0;
        for (size_t k = i + 1 - p; k <= i; k++)
            dev += fabs((high[k] + low[k] + close[k]) / 3.0 - sma);
        dev /= (double)p;
        double tp = (high[i] + low[i] + close[i]) / 3.0;
        if (dev > 0.0 && isfinite(dev))
            out[i] = (tp - sma) / (CCI_LAMBERT * dev);
    }
    return (long)(p - 1);
}

cci_signal cci_signal_at(const double *cci, size_t n, size_t i, double level) {
    if (!cci || i == 0 || i >= n || !(level > 0.0)) return CCI_SIG_NONE;
    double a = cci[i - 1], b = cci[i];
    if (a <= -level && b > -level) return CCI_SIG_LONG;
    if (a >= level && b < level) return CCI_SIG_SHORT;
    return CCI_SIG_NONE;
}
