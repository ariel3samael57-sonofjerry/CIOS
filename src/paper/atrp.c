#include <stdint.h>

static inline double atr_percent(double high, double low, double close, double prev_close) {
    double tr = high - low;
    if (prev_close > high) tr = prev_close - low;
    else if (prev_close < low) tr = high - prev_close;
    if (close == 0.0) return 0.0;
    return (tr / close) * 100.0;
}
