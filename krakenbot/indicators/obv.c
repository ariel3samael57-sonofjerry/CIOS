#include <stdint.h>

double obv(double close, double prev_close, double volume, double prev_obv) {
    if (close > prev_close) return prev_obv + volume;
    if (close < prev_close) return prev_obv - volume;
    return prev_obv;
}
