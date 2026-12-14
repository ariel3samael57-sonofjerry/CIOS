#include <stdint.h>

static double obv_momentum(double close, double prev_close, double vol, double prev_obv) {
    double obv = prev_obv;
    if (close > prev_close) obv += vol;
    else if (close < prev_close) obv -= vol;
    return obv - prev_obv;
}
