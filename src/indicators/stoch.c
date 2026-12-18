#include <stdint.h>

double stoch_crossover(double k, double d) {
    if (k > 80.0 && d > 80.0 && k < d) return -1.0;
    if (k < 20.0 && d < 20.0 && k > d) return 1.0;
    if (k > d) return 0.5;
    if (k < d) return -0.5;
    return 0.0;
}

static inline double stoch_k(double close, double low, double high, uint32_t period) {
    (void)period;
    if (high == low) return 50.0;
    return 100.0 * (close - low) / (high - low);
}

double stoch_paper(double close, double low, double high) {
    return stoch_k(close, low, high, 14);
}
#include <stddef.h>

double stoch_osc(double close, double high14, double low14) {
  if (high14 == low14) return 50.0;
  double k = 100.0 * (close - low14) / (high14 - low14);
  if (k < 0.0) k = 0.0;
  if (k > 100.0) k = 100.0;
  return k;
}


int stoch_crossover(double closes[], double lows[], double highs[], size_t n, int period, int* cross_up) {
    if (n < (size_t)period || period < 2) return 0;
    double hh = highs[0], ll = lows[0];
    for (size_t i = 1; i < (size_t)period; ++i) {
        if (highs[i] > hh) hh = highs[i];
        if (lows[i] < ll) ll = lows[i];
    }
    double k = 100.0 * (closes[period-1] - ll) / (hh - ll);
    static double prev_k = 50.0;
    *cross_up = (prev_k <= 20.0 && k > 20.0) ? 1 : 0;
    prev_k = k;
    return 1;
}
#include <stdint.h>

/* paper-only stochastic oscillator %K */
int32_t stoch_osc(const int32_t *high, const int32_t *low,
                  const int32_t *close, int32_t period, int32_t idx) {
    if (period <= 0 || idx < period - 1) return 0;
    int32_t hh = high[idx], ll = low[idx];
    for (int32_t i = 1; i < period; i++) {
        if (high[idx - i] > hh) hh = high[idx - i];
        if (low[idx - i] < ll) ll = low[idx - i];
    }
    int32_t range = hh - ll;
    if (range == 0) return 0;
    return (int32_t)((100 * (close[idx] - ll)) / range);
}
#include <stdint.h>

static inline int32_t stoch_cross(int32_t close, int32_t high, int32_t low, int32_t k_prev, int32_t d_prev) {
    int32_t range = high - low;
    if (range <= 0) return 0;
    int32_t k = 100 * (close - low) / range;
    int32_t d = (k + 2 * k_prev) / 3; /* signal */
    if ((k > d) && (k_prev <= d_prev)) return 1; /* bull cross */
    if ((k < d) && (k_prev >= d_prev)) return -1; /* bear cross */
    return 0;
}
#include <stdint.h>

/* paper-only stochastic oscillator for backtests */
float stoch_osc(const float *high, const float *low, const float *close,
                uint32_t len, uint32_t period) {
    if (len < period) return 50.0f;
    float hh = high[len-1], ll = low[len-1];
    for (uint32_t i = 1; i < period && i < len; ++i) {
        if (high[len-1-i] > hh) hh = high[len-1-i];
        if (low[len-1-i] < ll) ll = low[len-1-i];
    }
    float k = (hh == ll) ? 50.0f : 100.0f * (close[len-1] - ll) / (hh - ll);
    return k;
}
#include <stdint.h>

/* paper kraken: stochastic %K/%D crossover (freestanding C11) */
int32_t stoch_xover(const int32_t *hi, const int32_t *lo, const int32_t *cl,
                    uint32_t n, int32_t *k, int32_t *d) {
    if (n < 14) return -1;
    int32_t hh = hi[0], ll = lo[0];
    for (uint32_t i = 1; i < 14; i++) {
        if (hi[i] > hh) hh = hi[i];
        if (lo[i] < ll) ll = lo[i];
    }
    int32_t num = cl[13] - ll;
    int32_t den = hh - ll;
    *k = (den == 0) ? 50 : (100 * num) / den;
    *d = (*k + 50) / 2; /* stub %D */
    return (*k > *d) ? 1 : ((*k < *d) ? -1 : 0);
}

typedef struct { float k, d; } stoch_t;

int stoch_crossover(stoch_t p, stoch_t c) {
    if (p.k < p.d && c.k > c.d) return 1;
    if (p.k > p.d && c.k < c.d) return -1;
    return 0;
}
