#include <stdint.h>

double cci(const double *tp, const double *sma, const double *md, size_t n) {
    if (!tp || !sma || !md || n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double dev = tp[i] - sma[i];
        sum += dev < 0 ? -dev : dev;
    }
    double mean_dev = sum / n;
    if (mean_dev == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * mean_dev);
}

static inline double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *high, const double *low, const double *close,
           int n, int idx) {
    if (idx < n - 1) return 0.0;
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
    double cur = tp(high[idx], low[idx], close[idx]);
    return (cur - sma) / (0.015 * md);
}
#include <stdint.h>

static inline double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *high, const double *low, const double *close,
           double *sma_buf, double *md_buf, size_t n, size_t period) {
    if (n < period) return 0.0;
    double sum = 0.0;
    for (size_t i = n - period; i < n; ++i) sum += tp(high[i], low[i], close[i]);
    double sma = sum / period;
    double md = 0.0;
    for (size_t i = n - period; i < n; ++i) {
        double d = tp(high[i], low[i], close[i]) - sma;
        md += d < 0 ? -d : d;
    }
    md /= period;
    return (tp(high[n-1], low[n-1], close[n-1]) - sma) / (0.015 * md);
}
static double cci(double tp, double sma, double md) {
	if (md == 0.0) return 0.0;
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

double cci(const double *tp, const double *sma, const double *md, size_t n) {
    if (!n) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i)
        sum += fabs(tp[i] - sma[i]);
    double mean_dev = sum / n;
    if (mean_dev == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * mean_dev);
}
