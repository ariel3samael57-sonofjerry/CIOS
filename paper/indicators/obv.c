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
