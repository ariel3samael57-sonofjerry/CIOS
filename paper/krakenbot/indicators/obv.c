#include "obv.h"

double obv_update(double close, double volume, double prev_obv, double prev_close) {
    if (close > prev_close) return prev_obv + volume;
    if (close < prev_close) return prev_obv - volume;
    return prev_obv;
}

int64_t obv_update(int64_t prev, int64_t close, int64_t vol, int dir) {
    if (dir > 0) return prev + vol;
    if (dir < 0) return prev - vol;
    return prev;
}
