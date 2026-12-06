#include <math.h>
#include <stdint.h>

typedef struct {
    double mean;
    double variance;
    double std_dev;
} VolatilityStats;

VolatilityStats compute_volatility(const double *prices, size_t n) {
    VolatilityStats stats = {0.0, 0.0, 0.0};
    if (n < 2) return stats;

    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += prices[i];
    }
    stats.mean = sum / (double)n;

    double sq_diff_sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = prices[i] - stats.mean;
        sq_diff_sum += diff * diff;
    }
    stats.variance = sq_diff_sum / (double)(n - 1);
    stats.std_dev = sqrt(stats.variance);

    return stats;
}

double compute_atr(const double *high, const double *low, const double *close, size_t n, int period) {
    if (n < (size_t)period || period <= 0) return 0.0;

    double sum_tr = 0.0;
    for (size_t i = 0; i < (size_t)period; i++) {
        double tr = high[i] - low[i];
        if (i > 0) {
            double prev_close = close[i - 1];
            double diff1 = fabs(high[i] - prev_close);
            double diff2 = fabs(low[i] - prev_close);
            if (diff1 > tr) tr = diff1;
            if (diff2 > tr) tr = diff2;
        }
        sum_tr += tr;
    }

    double atr = sum_tr / (double)period;

    for (size_t i = (size_t)period; i < n; i++) {
        double tr = high[i] - low[i];
        double prev_close = close[i - 1];
        double diff1 = fabs(high[i] - prev_close);
        double diff2 = fabs(low[i] - prev_close);
        if (diff1 > tr) tr = diff1;
        if (diff2 > tr) tr = diff2;

        atr = (atr * (period - 1) + tr) / (double)period;
    }

    return atr;
}
