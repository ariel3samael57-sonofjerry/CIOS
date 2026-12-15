#include <stdint.h>

static inline double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

double cios_cci(double *tp, double *sma, double *md, size_t n) {
    if (!tp || !sma || !md || n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += cci(tp[i], sma[i], md[i]);
    return sum / n;
}
#include <stdint.h>

static inline int32_t cci_mean_rev(int32_t tp, int32_t sma, int32_t md) {
    if (md == 0) return 0;
    int64_t num = (int64_t)tp - sma;
    int64_t den = ((int64_t)md * 15) / 1000;
    if (den == 0) return 0;
    return (int32_t)(num / den);
}
