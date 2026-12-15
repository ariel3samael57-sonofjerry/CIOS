#include <stdint.h>

static double prev_close = 0.0;
static double obv = 0.0;

double obv_slope(double close, double vol) {
    if (prev_close == 0.0) {
        prev_close = close;
        return 0.0;
    }
    if (close > prev_close) obv += vol;
    else if (close < prev_close) obv -= vol;
    double slope = obv - prev_close;
    prev_close = close;
    return slope;
}
