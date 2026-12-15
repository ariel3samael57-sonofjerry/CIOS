#include "filter.h"

double cci(const double *tp, const double *sma, size_t n, double mad) {
    if (n == 0 || mad == 0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * mad);
}

int evolve_filter_cci(double *out, const double *high, const double *low, const double *close, size_t len) {
    if (!out || !high || !low || !close || len < 20) return -1;
    for (size_t i = 20; i < len; ++i) {
        double tp = (high[i] + low[i] + close[i]) / 3.0;
        double sum = 0.0;
        for (size_t j = i-19; j <= i; ++j) sum += (high[j] + low[j] + close[j]) / 3.0;
        double sma = sum / 20.0;
        double mad = 0.0;
        for (size_t j = i-19; j <= i; ++j) mad += fabs(((high[j] + low[j] + close[j]) / 3.0) - sma);
        out[i] = cci(&tp, &sma, 1, mad / 20.0);
    }
    return 0;
}
