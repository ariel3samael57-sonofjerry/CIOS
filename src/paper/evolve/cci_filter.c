#include <stdint.h>

static inline double cci_filter(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

int paper_evolve_cci_apply(double *series, size_t n, double *out) {
    if (!series || !out || n < 20) return 0;
    double sum = 0.0, md = 0.0;
    for (size_t i = 0; i < n; i++) sum += series[i];
    double sma = sum / n;
    for (size_t i = 0; i < n; i++) md += (series[i] > sma ? series[i] - sma : sma - series[i]);
    md /= n;
    out[0] = cci_filter(series[n-1], sma, md);
    return 1;
}
