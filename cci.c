#include <stdint.h>

static inline double cci_paper(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

double cios_cci_variant(const double *prices, size_t n, size_t period) {
    if (n < period || period < 1) return 0.0;
    double sum = 0.0, sumd = 0.0;
    for (size_t i = n - period; i < n; ++i) sum += prices[i];
    double sma = sum / period;
    for (size_t i = n - period; i < n; ++i) {
        double tp = prices[i];
        sumd += (tp > sma ? tp - sma : sma - tp);
    }
    return cci_paper(prices[n-1], sma, sumd / period);
}
