#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t volume) {
    if (close > prev_close) {
        return prev_obv + (int64_t)volume;
    } else if (close < prev_close) {
        return prev_obv - (int64_t)volume;
    }
    return prev_obv;
}
#include <stdint.h>

int64_t obv_trend_confirm(const int64_t *closes, const int64_t *volumes, size_t n, int64_t *obv_out) {
    if (n < 2) return 0;
    int64_t obv = 0;
    for (size_t i = 1; i < n; ++i) {
        if (closes[i] > closes[i-1]) obv += volumes[i];
        else if (closes[i] < closes[i-1]) obv -= volumes[i];
        if (obv_out) obv_out[i] = obv;
    }
    return obv > 0 ? 1 : (obv < 0 ? -1 : 0);
}
static double obv(double close, double prev_close, double volume, double prev_obv) {
    if (close > prev_close) return prev_obv + volume;
    if (close < prev_close) return prev_obv - volume;
    return prev_obv;
}
/* paper-only OBV trend confirmation */
int obv_trend_confirm(const int *close, const long *vol, int n, int *obv) {
    if (n < 2) return 0;
    obv[0] = 0;
    for (int i = 1; i < n; i++) {
        if (close[i] > close[i-1]) obv[i] = obv[i-1] + (int)vol[i];
        else if (close[i] < close[i-1]) obv[i] = obv[i-1] - (int)vol[i];
        else obv[i] = obv[i-1];
    }
    return (obv[n-1] > obv[n-2]) ? 1 : 0;
}
#include <stdint.h>

/* paper-only OBV volume confirmation */
int64_t obv_confirm(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
    if (close > prev_close) return prev_obv + (int64_t)vol;
    if (close < prev_close) return prev_obv - (int64_t)vol;
    return prev_obv;
}

/* paper-only OBV stub for evolve */
double obv_update(double close, double volume, double prev) {
    if (close > prev) return prev + volume;
    if (close < prev) return prev - volume;
    return prev;
}
