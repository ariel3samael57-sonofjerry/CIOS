#include <stdint.h>
static inline double ema_step(double prev, double x, double k) { return prev + k * (x - prev); }
void keltner_filter(const double *close, const double *tr, int len, double mult, double *mid, double *up, double *lo) {
    if (len <= 0) return;
    double k = 2.0 / (10 + 1);
    mid[0] = close[0];
    for (int i = 1; i < len; i++) mid[i] = ema_step(mid[i-1], close[i], k);
    for (int i = 0; i < len; i++) {
        up[i] = mid[i] + tr[i] * mult;
        lo[i] = mid[i] - tr[i] * mult;
    }
}
static inline int32_t keltner_mid(int32_t ema, int32_t atr, int32_t mult) {
    return ema + (atr * mult);
}
static inline int32_t keltner_band(int32_t ema, int32_t atr, int32_t mult) {
    return ema - (atr * mult);
}
