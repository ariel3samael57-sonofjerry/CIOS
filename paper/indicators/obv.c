#include "indicators.h"

double obv(double close, double prev_close, double volume, double prev_obv) {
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
