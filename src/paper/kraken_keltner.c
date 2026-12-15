#include <stdint.h>

void keltner_channel(double *close, double *high, double *low, int n, double *mid, double *upper, double *lower) {
    double ema = close[0];
    double atr = high[0] - low[0];
    for (int i = 1; i < n; i++) {
        ema = ema * 0.9 + close[i] * 0.1;
        double tr = high[i] - low[i];
        if (tr < close[i-1] - low[i]) tr = close[i-1] - low[i];
        if (tr < high[i] - close[i-1]) tr = high[i] - close[i-1];
        atr = atr * 0.9 + tr * 0.1;
        mid[i] = ema;
        upper[i] = ema + 2.0 * atr;
        lower[i] = ema - 2.0 * atr;
    }
}

static inline int32_t keltner_breakout(const int32_t *close, const int32_t *high, const int32_t *low, int32_t period, int32_t mult, int32_t n) {
    if (n < period) return 0;
    int64_t sum = 0, atr_sum = 0;
    for (int32_t i = n - period; i < n; ++i) {
        sum += close[i];
        int32_t tr = high[i] - low[i];
        if (i > 0) {
            int32_t hl = high[i] - close[i-1]; if (hl < 0) hl = -hl;
            int32_t ll = close[i-1] - low[i]; if (ll < 0) ll = -ll;
            if (tr < hl) tr = hl; if (tr < ll) tr = ll;
        }
        atr_sum += tr;
    }
    int32_t sma = (int32_t)(sum / period);
    int32_t atr = (int32_t)(atr_sum / period);
    int32_t upper = sma + mult * atr;
    int32_t lower = sma - mult * atr;
    if (close[n-1] > upper) return 1;
    if (close[n-1] < lower) return -1;
    return 0;
}
#include <stdint.h>

bool keltner_breakout(double price, double ema, double atr, double mult) {
    if (atr <= 0.0 || mult <= 0.0) return false;
    double upper = ema + atr * mult;
    return price > upper;
}

static inline int keltner_breakout(uint64_t close, uint64_t ema, uint64_t atr, uint64_t mult) {
    uint64_t upper = ema + (atr * mult);
    uint64_t lower = ema - (atr * mult);
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
