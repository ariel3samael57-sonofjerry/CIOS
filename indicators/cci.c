double cci(double tp, double sma, double md) {
#include <stdint.h>

static inline double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *high, const double *low, const double *close,
           double *out, size_t n, size_t period) {
    if (n < period) return 0.0;
    for (size_t i = period - 1; i < n; ++i) {
        double sum = 0.0;
        for (size_t j = 0; j < period; ++j) sum += tp(high[i-j], low[i-j], close[i-j]);
        double sma = sum / period;
        double md = 0.0;
        for (size_t j = 0; j < period; ++j) {
            double d = tp(high[i-j], low[i-j], close[i-j]) - sma;
            md += d < 0 ? -d : d;
        }
        md /= period;
        out[i] = md == 0.0 ? 0.0 : (tp(high[i], low[i], close[i]) - sma) / (0.015 * md);
    }
    return 1.0;
}
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

static double cci(const double *tp, const double *sma, const double *md, int n) {
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

void cci_series(const double *tp, const double *sma,
                const double *md, double *out, size_t n) {
    for (size_t i = 0; i < n; ++i)
        out[i] = cci(tp[i], sma[i], md[i]);
}
/* existing body preserved */
    if (n <= 0 || md[n-1] == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * md[n-1]);
}
#include <stdint.h>

static inline double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

double indicator_cci(const double *tp, const double *sma, const double *md, size_t n) {
    if (!tp || !sma || !md || n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += cci(tp[i], sma[i], md[i]);
    }
    return sum / n;
}
double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
