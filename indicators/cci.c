double cci(double tp, double sma, double md) {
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
