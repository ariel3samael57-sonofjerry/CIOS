#include <stdint.h>

typedef struct {
    double upper;
    double lower;
    double mid;
} keltner_t;

static double ema(const double *prices, size_t n, size_t period) {
    if (n == 0 || period == 0) return 0.0;
    double k = 2.0 / (period + 1.0);
    double e = prices[0];
    for (size_t i = 1; i < n; i++) {
        e = prices[i] * k + e * (1.0 - k);
    }
    return e;
}

static double atr(const double *high, const double *low, const double *close, size_t n, size_t period) {
    if (n < 2 || period == 0) return 0.0;
    double sum = 0.0;
    size_t count = 0;
    for (size_t i = 1; i < n; i++) {
        double tr = high[i] - low[i];
        double pc = close[i-1];
        if (high[i] - pc > tr) tr = high[i] - pc;
        if (pc - low[i] > tr) tr = pc - low[i];
        sum += tr;
        count++;
        if (count >= period) break;
    }
    if (count == 0) return 0.0;
    return sum / (double)count;
}

keltner_t keltner_breakout(const double *high, const double *low, const double *close, size_t n, size_t period, double mult) {
    keltner_t kc;
    kc.mid = ema(close, n, period);
    double a = atr(high, low, close, n, period);
    kc.upper = kc.mid + mult * a;
    kc.lower = kc.mid - mult * a;
    return kc;
}

int keltner_signal(const double *close, const keltner_t *kc) {
    if (!close || !kc) return 0;
    if (close[0] > kc->upper) return 1;
    if (close[0] < kc->lower) return -1;
    return 0;
}
