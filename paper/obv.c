#include <stdint.h>

double paper_obv(double prev, double close, double prev_close, double vol) {
    if (close > prev_close) return prev + vol;
    if (close < prev_close) return prev - vol;
    return prev;
}
#include <stdint.h>

static int64_t obv_state = 0;

int64_t obv_update(int64_t close, int64_t prev_close, uint64_t volume) {
    if (close > prev_close) obv_state += (int64_t)volume;
    else if (close < prev_close) obv_state -= (int64_t)volume;
    return obv_state;
}
double obv(double c, double pc, double v, double po) {
    if (c > pc) return po + v;
    if (c < pc) return po - v;
    return po;
}
#include <stdint.h>

int64_t obv_update(int64_t prev_obv, int64_t prev_close, int64_t close, uint64_t volume) {
    if (close > prev_close) {
        return prev_obv + (int64_t)volume;
    } else if (close < prev_close) {
        return prev_obv - (int64_t)volume;
    }
    return prev_obv;
}
#include <stdint.h>

double cios_paper_obv(double close, double vol, double prev_obv, double prev_close) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
#include <stdint.h>

static int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t volume) {
    if (close > prev_close) return prev_obv + (int64_t)volume;
    if (close < prev_close) return prev_obv - (int64_t)volume;
    return prev_obv;
}

static int obv_divergence(int64_t price_slope, int64_t obv_slope) {
    if (price_slope > 0 && obv_slope < 0) return 1;
    if (price_slope < 0 && obv_slope > 0) return -1;
    return 0;
}
