#include <stdint.h>

static double sma(const double *x, size_t n, size_t p) {
    double s = 0.0;
    for (size_t i = n - p; i < n; i++) s += x[i];
    return s / p;
}

void stoch_kd(const double *high, const double *low, const double *close,
              double *k, double *d, size_t n, size_t p, size_t d_p) {
    for (size_t i = p - 1; i < n; i++) {
        double hh = high[i], ll = low[i];
        for (size_t j = i - p + 1; j < i; j++) {
            if (high[j] > hh) hh = high[j];
            if (low[j] < ll) ll = low[j];
        }
        k[i] = (close[i] - ll) / (hh - ll) * 100.0;
    }
    for (size_t i = p + d_p - 2; i < n; i++)
        d[i] = sma(k, i + 1, d_p);
}

static inline int32_t stoch_k(int32_t close, int32_t low, int32_t high) {
    if (high == low) return 50;
    return (int32_t)(100 * (close - low) / (high - low));
}

int stoch_cross(int32_t closes[], int32_t highs[], int32_t lows[], int n, int k_period) {
    if (n < k_period) return 0;
    int32_t k_now = stoch_k(closes[n-1], lows[n-1], highs[n-1]);
    int32_t k_prev = stoch_k(closes[n-2], lows[n-2], highs[n-2]);
    if (k_prev < 20 && k_now > 20) return 1;
    if (k_prev > 80 && k_now < 80) return -1;
    return 0;
}
