#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t vol) {
    if (close > prev_close) return prev_obv + (int64_t)vol;
    if (close < prev_close) return prev_obv - (int64_t)vol;
    return prev_obv;
}
#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t volume) {
    if (close > prev_close) return prev_obv + (int64_t)volume;
    if (close < prev_close) return prev_obv - (int64_t)volume;
    return prev_obv;
}
#include <stdint.h>

int64_t cios_obv_flow(int64_t close, int64_t vol, int64_t prev_obv, int64_t prev_close) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
double cios_obv(double close, double prev_close, double vol, double prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
