static double cci(double tp, double sma, double md) {
	if (md == 0.0) return 0.0;
double cci(const double *tp, const double *sma, const double *md, size_t n) {
    if (n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum += fabs(tp[i] - sma[i]);
    }
    double mean_dev = sum / n;
    if (mean_dev == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * mean_dev);
}

	return (tp - sma) / (0.015 * md);
}
#include <stdint.h>

static inline double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *high, const double *low, const double *close,
           uint32_t len, uint32_t period) {
    if (len < period) return 0.0;
    double sum = 0.0, md = 0.0;
    for (uint32_t i = len - period; i < len; i++) sum += tp(high[i], low[i], close[i]);
    double sma = sum / period;
    for (uint32_t i = len - period; i < len; i++) {
        double d = tp(high[i], low[i], close[i]) - sma;
        md += d < 0 ? -d : d;
    }
    md /= period;
    return (tp(high[len-1], low[len-1], close[len-1]) - sma) / (0.015 * md);
}
